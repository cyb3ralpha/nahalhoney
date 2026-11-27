"""Nahal Honey — storefront pages, order/review API, SEO files and the single owner dashboard."""
import json
import re
from collections import OrderedDict
from datetime import datetime

from django import forms
from django.conf import settings as django_settings
from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.core.paginator import Paginator
from django.db import transaction
from django.utils.html import escape
from django.db.models import Count, ProtectedError, Q, Sum
from django.forms import inlineformset_factory
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.safestring import mark_safe
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .models import (Category, DeliveryRate, HeroSlide, Order, OrderItem, Product,
                     ProductVariant, Review, SiteSettings, delivery_charge_for)

# =====================================================================
# Forms
# =====================================================================

def styled(form_class):
    """Give every non-checkbox widget the dashboard's input style."""
    init = form_class.__init__

    def __init__(self, *args, **kwargs):
        init(self, *args, **kwargs)
        for f in self.fields.values():
            if not isinstance(f.widget, forms.CheckboxInput):
                f.widget.attrs.setdefault("class", "input")
    form_class.__init__ = __init__
    return form_class


PHONE_RE = re.compile(r"^\+?[\d\s-]{10,16}$")


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ["full_name", "email", "phone", "address", "city"]

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        if not PHONE_RE.match(phone):
            raise forms.ValidationError("Enter a valid phone number, e.g. 0300 1234567.")
        return phone

    def clean_city(self):
        return self.cleaned_data["city"].strip().title()


class ReviewForm(forms.ModelForm):
    rating = forms.TypedChoiceField(choices=[(i, i) for i in range(1, 6)], coerce=int)

    class Meta:
        model = Review
        fields = ["name", "city", "rating", "text"]

    def clean_text(self):
        text = self.cleaned_data["text"].strip()
        if len(text) < 10:
            raise forms.ValidationError("Please write at least a few words (10+ characters).")
        return text


@styled
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ["name", "urdu_name", "category", "display_order", "image", "image_alt",
                  "description", "is_active", "ingredients", "floral_source", "origin", "storage"]
        labels = {"is_active": "Show on website", "image": "Product Picture", "image_alt": "Image alt text",
                  "ingredients": "Ingredients (verified)", "floral_source": "Floral source (verified)",
                  "origin": "Origin (verified)", "storage": "Storage instructions"}
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Sidr Honey"}),
            "urdu_name": forms.TextInput(attrs={"placeholder": "e.g. خالص بیری کا شہد", "dir": "rtl"}),
            "display_order": forms.NumberInput(attrs={"placeholder": "Smaller numbers appear first"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "Brief description of the product..."}),
            "ingredients": forms.TextInput(attrs={"placeholder": "Leave empty unless confirmed"}),
            "floral_source": forms.TextInput(attrs={"placeholder": "Leave empty unless confirmed"}),
            "origin": forms.TextInput(attrs={"placeholder": "Leave empty unless confirmed"}),
            "image": forms.ClearableFileInput(attrs={
                "accept": "image/*", "data-rec-w": 1000, "data-rec-h": 1250,
                "data-min-w": 640, "data-min-h": 800}),
        }
        help_texts = {"image": "Recommended: 1000 × 1250 px (portrait 4:5), JPG or WebP under 300 KB. "
                               "Place the product in the centre on a plain background.",
                      "image_alt": "Describes the photo for Google and screen readers.",
                      "display_order": "Lower numbers appear first."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].empty_label = "Select a category"
        self.fields["image_alt"].widget.attrs["placeholder"] = "e.g. Nahal Sidr Honey 1kg jar"
        self.fields["storage"].widget.attrs["placeholder"] = "Leave empty unless confirmed"


@styled
class VariantForm(forms.ModelForm):
    class Meta:
        model = ProductVariant
        fields = ["weight", "price", "old_price", "out_of_stock", "display_order"]
        widgets = {
            "weight": forms.TextInput(attrs={"placeholder": "e.g. 500g"}),
            "price": forms.NumberInput(attrs={"placeholder": "0"}),
            "old_price": forms.NumberInput(attrs={"placeholder": "Optional"}),
        }


VariantFormSet = inlineformset_factory(
    Product, ProductVariant, form=VariantForm, extra=0, min_num=1, validate_min=True, can_delete=True)


@styled
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "display_order"]
        widgets = {"name": forms.TextInput(attrs={"placeholder": "New category, e.g. Dates"})}


@styled
class DeliveryRateForm(forms.ModelForm):
    class Meta:
        model = DeliveryRate
        fields = ["category", "weight", "charge"]
        widgets = {"weight": forms.TextInput(attrs={"placeholder": "Weight (e.g. 1kg)"}),
                   "charge": forms.NumberInput(attrs={"placeholder": "Charge (PKR)"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].empty_label = "Select a category"

    def validate_unique(self):
        pass  # an existing category+weight rate is updated instead


@styled
class SlideForm(forms.ModelForm):
    class Meta:
        model = HeroSlide
        fields = ["title", "description", "image", "display_order", "is_active"]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 2}),
            "image": forms.ClearableFileInput(attrs={
                "accept": "image/*", "data-rec-w": 1920, "data-rec-h": 1080,
                "data-min-w": 1280, "data-min-h": 720}),
        }
        help_texts = {"image": "Recommended: 1920 × 1080 px (landscape 16:9), JPG or WebP under 500 KB. "
                               "The title is written on the left, so keep the main subject in the centre or right."}


def image_fit(image, rec_w, rec_h, min_w, min_h):
    """Describe how well an uploaded image matches the recommended size."""
    try:
        w, h = image.width, image.height
    except (OSError, ValueError):
        return {"size": "unknown", "ok": False, "note": "File missing"}
    ratio, want = w / h, rec_w / rec_h
    if w < min_w or h < min_h:
        note = "Too small — may look blurry"
    elif abs(ratio - want) / want > 0.15:
        note = "Wrong shape — will be cropped"
    else:
        return {"size": f"{w} × {h}", "ok": True, "note": "Good fit"}
    return {"size": f"{w} × {h}", "ok": False, "note": note}


CONTACT_FIELDS = ["phone", "phone_2", "whatsapp", "email", "address", "support_hours",
                  "facebook", "instagram", "tiktok"]
SEO_FIELDS = ["home_seo_title", "home_meta_description"]


@styled
class StoreSettingsForm(forms.ModelForm):
    class Meta:
        model = SiteSettings
        exclude = CONTACT_FIELDS + SEO_FIELDS + ["store_name"]  # these are fixed in templates/index.html
        help_texts = {"default_delivery_charge": "Charged when no category/weight rate is higher.",
                      "free_delivery_over": "Order subtotal for free delivery. Use 0 to turn off.",
                      "happy_customers": "e.g. 5,000+", "rating": "e.g. 4.9/5"}


# =====================================================================
# Storefront
# =====================================================================

# Contact details are written directly in templates/index.html. Google's business info below
# uses this copy: when you change the phone, email or address there, change it here too.
CONTACT = {"phone": "0313 9112119", "email": "info@nahalhoney.com", "address": "International Honey Market, Tarnab Farm G.T. Road"}


def asset_version():
    """Changes whenever style.css or main.js is edited, so browsers never use a stale cached copy."""
    static_dir = django_settings.BASE_DIR / "static"
    return max(int((static_dir / f).stat().st_mtime) for f in ("css/style.css", "js/main.js"))


def base_url(request):
    """Canonical site address. Set SITE_URL (e.g. https://nahalhoney.com) in production."""
    return (getattr(django_settings, "SITE_URL", "") or f"{request.scheme}://{request.get_host()}").rstrip("/")


def ld_json(data):
    """Structured data for <script type="application/ld+json">, safe to embed in HTML."""
    return mark_safe(json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))


@ensure_csrf_cookie
def index(request):
    """The whole storefront is a single page."""
    products = [p for p in Product.objects.filter(is_active=True)
                .select_related("category").prefetch_related("variants") if p.variants.all()]
    settings = SiteSettings.load()
    url = base_url(request)
    store = {
        "products": [{
            "id": p.id, "name": p.name, "urdu": p.urdu_name, "category": p.category.name,
            "category_id": p.category_id, "description": p.description,
            "image": p.image.url if p.image else "", "alt": p.alt, "facts": p.facts,
            "order": p.display_order, "created": p.created_at.isoformat(),
            "variants": [{"id": v.id, "weight": v.weight, "price": v.price,
                          "old": v.old_price if v.is_on_sale else None, "oos": v.out_of_stock}
                         for v in p.variants.all()],
        } for p in products],
        "categories": [c.name for c in Category.objects.all()],
        "rates": [{"category_id": r.category_id, "weight": r.weight, "charge": r.charge}
                  for r in DeliveryRate.objects.all()],
        "default_delivery": settings.default_delivery_charge,
        "free_over": settings.free_delivery_over,
    }
    reviews = Review.objects.filter(is_published=True)
    count = reviews.count()
    avg = round(sum(r.rating for r in reviews) / count, 1) if count else 0

    # structured data (schema.org) built only from real page facts
    store_id = url + "/#store"
    prices = [v.price for p in products for v in p.variants.all()]
    shipping = {"@type": "OfferShippingDetails",
                "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "PK"},
                "shippingRate": {"@type": "MonetaryAmount", "value": settings.default_delivery_charge,
                                 "currency": "PKR"}}
    schema = [
        {"@context": "https://schema.org", "@type": "Store", "@id": store_id, "name": "Nahal Honey",
         "url": url + "/", "logo": url + static("images/logo.jpeg"), "image": url + static("images/logo.jpeg"),
         "email": CONTACT["email"], "telephone": "+92-313-9112119",
         "address": {"@type": "PostalAddress", "streetAddress": CONTACT["address"],
                     "addressLocality": "Peshawar", "addressRegion": "Khyber Pakhtunkhwa", "addressCountry": "PK"},
         "areaServed": {"@type": "Country", "name": "Pakistan"},
         "paymentAccepted": "Cash on Delivery", "currenciesAccepted": "PKR",
         **({"priceRange": f"Rs {min(prices):,} – Rs {max(prices):,}"} if prices else {})},
        {"@context": "https://schema.org", "@type": "WebSite", "name": "Nahal Honey", "url": url + "/",
         "inLanguage": "en-PK", "publisher": {"@id": store_id}},
    ] + [{
        "@context": "https://schema.org", "@type": "Product", "@id": f"{url}/?product={p.id}",
        "name": p.name, **({"alternateName": p.urdu_name} if p.urdu_name else {}),
        "sku": f"NH-{p.id}", "image": url + p.image.url, "description": p.description[:300],
        "brand": {"@type": "Brand", "name": "Nahal Honey"}, "category": p.category.name,
        "offers": [{"@type": "Offer", "name": f"{p.name} {v.weight}", "sku": f"NH-{p.id}-{v.id}",
                    "price": str(v.price), "priceCurrency": "PKR", "url": f"{url}/?product={p.id}",
                    "itemCondition": "https://schema.org/NewCondition",
                    "availability": "https://schema.org/" + ("OutOfStock" if v.out_of_stock else "InStock"),
                    "seller": {"@id": store_id}, "shippingDetails": shipping}
                   for v in p.variants.all()],
    } for p in products]

    return render(request, "index.html", {
        "site": settings, "slides": HeroSlide.objects.filter(is_active=True), "store": store,
        "reviews": reviews[:12], "review_count": count, "review_avg": avg,
        "canonical": url + "/", "base": url, "schema": ld_json(schema), "v": asset_version()})


def sitemap(request):
    """One page, with its product and banner photos listed so Google Images can index them."""
    url = base_url(request)
    images = [p.image.url for p in Product.objects.filter(is_active=True) if p.image]
    images += [s.image.url for s in HeroSlide.objects.filter(is_active=True) if s.image]
    tags = "".join(f"<image:image><image:loc>{escape(url + i)}</image:loc></image:image>" for i in images)
    return HttpResponse('<?xml version="1.0" encoding="UTF-8"?>'
                        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">'
                        f"<url><loc>{escape(url)}/</loc>{tags}</url></urlset>",
                        content_type="application/xml")


def media_file(request, path):
    """Pictures on the live site: dashboard uploads from the database, others from media/."""
    import mimetypes
    from django.core.files.storage import default_storage
    try:
        f = default_storage.open(path)
    except Exception:
        raise Http404("Picture not found")
    response = FileResponse(f, content_type=mimetypes.guess_type(path)[0] or "application/octet-stream")
    response["Cache-Control"] = "public, max-age=604800"  # a week; new uploads get new names
    return response


def robots(request):
    return HttpResponse("User-agent: *\nDisallow: /dashboard/\nDisallow: /admin\nDisallow: /api/\n\n"
                        f"Sitemap: {base_url(request)}/sitemap.xml\n", content_type="text/plain")


@require_POST
def submit_review(request):
    """Customers submit reviews from the website; they wait for admin approval."""
    try:
        data = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        data = {}
    if data.get("website"):  # hidden honeypot field: bots fill it, people don't
        return JsonResponse({"ok": True})
    form = ReviewForm(data)
    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)
    form.save()
    return JsonResponse({"ok": True})


@require_POST
def place_order(request):
    try:
        data = json.loads(request.body or b"{}")
    except (ValueError, UnicodeDecodeError):
        data = {}
    form = CheckoutForm(data.get("customer") or {})
    if not form.is_valid():
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)

    wanted = {}
    for item in data.get("items") if isinstance(data.get("items"), list) else []:
        try:
            vid, qty = int(item.get("variant_id")), int(item.get("qty", 1))
        except (TypeError, ValueError, AttributeError):
            continue
        if qty > 0:
            wanted[vid] = min(wanted.get(vid, 0) + qty, 50)
    variants = (ProductVariant.objects.select_related("product")
                .filter(pk__in=wanted, product__is_active=True, out_of_stock=False))
    lines = [{"variant": v, "weight": v.weight, "price": v.price, "qty": wanted[v.pk],
              "category_id": v.product.category_id} for v in variants]
    if not lines:
        return JsonResponse({"ok": False, "errors": {"__all__": [
            "Your cart is empty or its items are no longer available."]}}, status=400)

    subtotal = sum(line["price"] * line["qty"] for line in lines)
    delivery = delivery_charge_for(lines, subtotal)
    with transaction.atomic():
        order = form.save(commit=False)
        order.subtotal, order.delivery_charge, order.total = subtotal, delivery, subtotal + delivery
        order.save()
        OrderItem.objects.bulk_create([
            OrderItem(order=order, variant=line["variant"], product_name=line["variant"].product.name,
                      weight=line["weight"], unit_price=line["price"], quantity=line["qty"])
            for line in lines])
    return JsonResponse({"ok": True, "order_number": order.order_number, "total": order.total})


# =====================================================================
# Owner dashboard — one URL, one template. GET ?tab=..., POST action=...
# =====================================================================

TABS = ["overview", "products", "orders", "reviews", "delivery", "slides", "settings"]


def _monthly_revenue(months=12):
    now = timezone.localtime()
    keys, y, m = [], now.year, now.month
    for _ in range(months):
        keys.append((y, m))
        y, m = (y, m - 1) if m > 1 else (y - 1, 12)
    buckets = OrderedDict((k, 0) for k in reversed(keys))
    start = timezone.make_aware(datetime(*keys[-1], 1))
    for o in Order.objects.filter(created_at__gte=start).only("created_at", "total"):
        d = timezone.localtime(o.created_at)
        if (d.year, d.month) in buckets:
            buckets[(d.year, d.month)] += o.total
    peak = max(buckets.values()) or 1
    return [{"label": datetime(y, m, 1).strftime("%b %y"), "value": v, "pct": round(v * 100 / peak)}
            for (y, m), v in buckets.items()]


def _save_product(request):
    pk = request.POST.get("pk")
    product = get_object_or_404(Product, pk=pk) if pk else None
    form = ProductForm(request.POST, request.FILES, instance=product)
    formset = VariantFormSet(request.POST, instance=product or Product(), prefix="v")
    if form.is_valid() and formset.is_valid():
        product = form.save()
        formset.instance = product
        formset.save()
        messages.success(request, f"“{product.name}” saved.")
        return None
    messages.error(request, "Please fix the errors below.")
    return {"tab": "products", "edit": pk or "new", "form": form, "formset": formset}


def _delete(model, label):
    def action(request):
        obj = get_object_or_404(model, pk=request.POST.get("pk"))
        try:
            obj.delete()
            messages.success(request, f"{label} deleted.")
        except ProtectedError:
            messages.error(request, f"This {label.lower()} still has products. Move or delete them first.")
    return action


def _save_simple(form_class, tab, key, label, instance=None, files=False):
    def action(request):
        obj = instance() if callable(instance) else None
        if not obj and request.POST.get("pk"):
            obj = get_object_or_404(form_class._meta.model, pk=request.POST["pk"])
        form = form_class(request.POST, request.FILES if files else None, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f"{label} saved.")
            return None
        return {"tab": tab, key: form, "edit": request.POST.get("pk") or "new"}
    return action


def _save_rate(request):
    form = DeliveryRateForm(request.POST)
    if not form.is_valid():
        return {"tab": "delivery", "rate_form": form}
    DeliveryRate.objects.update_or_create(
        category=form.cleaned_data["category"], weight=form.cleaned_data["weight"].strip(),
        defaults={"charge": form.cleaned_data["charge"]})
    messages.success(request, "Delivery charge saved.")


def _order_status(request):
    order = get_object_or_404(Order, pk=request.POST.get("pk"))
    if request.POST.get("status") in dict(Order.STATUS_CHOICES):
        order.status = request.POST["status"]
        order.save(update_fields=["status"])
        messages.success(request, f"Order {order.order_number} marked {order.get_status_display()}.")


def _publish_review(publish):
    def action(request):
        review = get_object_or_404(Review, pk=request.POST.get("pk"))
        review.is_published = publish
        review.save(update_fields=["is_published"])
        messages.success(request, f"Review by {review.name} {'published' if publish else 'hidden from the website'}.")
    return action


def _change_password(request):
    form = PasswordChangeForm(request.user, request.POST)
    if form.is_valid():
        update_session_auth_hash(request, form.save())
        messages.success(request, "Password changed successfully.")
        return None
    return {"tab": "settings", "password_form": form}


ACTIONS = {
    "save_product": _save_product,
    "delete_product": _delete(Product, "Product"),
    "save_category": _save_simple(CategoryForm, "products", "category_form", "Category"),
    "delete_category": _delete(Category, "Category"),
    "order_status": _order_status,
    "delete_order": _delete(Order, "Order"),
    "publish_review": _publish_review(True),
    "unpublish_review": _publish_review(False),
    "delete_review": _delete(Review, "Review"),
    "save_rate": _save_rate,
    "delete_rate": _delete(DeliveryRate, "Delivery charge"),
    "save_slide": _save_simple(SlideForm, "slides", "slide_form", "Slide", files=True),
    "delete_slide": _delete(HeroSlide, "Slide"),
    "save_settings": _save_simple(StoreSettingsForm, "settings", "settings_form", "Store settings",
                                  instance=SiteSettings.load),
    "change_password": _change_password,
}


def dashboard(request):
    site = SiteSettings.load()
    user = request.user

    # ---- login / logout ----
    if request.method == "POST" and request.POST.get("action") == "logout":
        logout(request)
        return redirect("dashboard")
    if not (user.is_authenticated and user.is_staff):
        form = AuthenticationForm(request, data=request.POST or None)
        if request.method == "POST" and form.is_valid() and form.get_user().is_staff:
            login(request, form.get_user())
            return redirect("dashboard")
        return render(request, "dashboard.html", {"site": site, "login_form": form, "v": asset_version(),
                                                  "login_failed": request.method == "POST"})

    # ---- actions ----
    bound = {}
    if request.method == "POST":
        action = ACTIONS.get(request.POST.get("action"))
        bound = (action(request) if action else None) or {}
        if not bound:
            nxt = request.POST.get("next", "")
            if nxt.startswith("?"):  # forms send "?tab=products" — make it a full path
                nxt = reverse("dashboard") + nxt
            safe = url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()})
            return redirect(nxt if nxt and safe else "dashboard")

    tab = bound.get("tab") or request.GET.get("tab")
    tab = tab if tab in TABS else "overview"
    edit = bound.get("edit") or request.GET.get("edit")
    ctx = {"site": site, "tab": tab, "edit": edit, "v": asset_version(),
           "pending": Order.objects.filter(status=Order.STATUS_PENDING).count(),
           "pending_reviews": Review.objects.filter(is_published=False).count()}

    if tab == "overview":
        revenue = _monthly_revenue()
        peak = max(m["value"] for m in revenue)
        counts = dict(Order.objects.values_list("status").annotate(c=Count("id")))
        ctx.update(revenue=revenue,
                   ticks=[round(peak * f / 4) for f in (4, 3, 2, 1, 0)],
                   status_counts=[(label, counts.get(key, 0), key) for key, label in Order.STATUS_CHOICES],
                   total=Order.objects.aggregate(s=Sum("total"))["s"] or 0,
                   delivered=Order.objects.filter(status=Order.STATUS_DELIVERED)
                   .aggregate(s=Sum("total"))["s"] or 0,
                   order_count=Order.objects.count(), product_count=Product.objects.count(),
                   recent=Order.objects.all()[:5])
    elif tab == "products":
        product = get_object_or_404(Product, pk=edit) if edit and edit != "new" else None
        if edit:
            ctx.update(product=product,
                       form=bound.get("form") or ProductForm(instance=product),
                       formset=bound.get("formset") or VariantFormSet(instance=product or Product(), prefix="v"))
        q = request.GET.get("q", "").strip()
        qs = Product.objects.select_related("category").prefetch_related("variants")
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(urdu_name__icontains=q))
        products = list(qs)
        for p in products:
            p.fit = image_fit(p.image, 1000, 1250, 640, 800)
        ctx.update(products=products, q=q, categories=Category.objects.all(),
                   category_form=bound.get("category_form") or CategoryForm())
    elif tab == "orders":
        q, status = request.GET.get("q", "").strip(), request.GET.get("status", "")
        qs = Order.objects.prefetch_related("items")
        if q:
            qs = qs.filter(Q(order_number__icontains=q) | Q(full_name__icontains=q) | Q(phone__icontains=q))
        if status:
            qs = qs.filter(status=status)
        ctx.update(page=Paginator(qs, 10).get_page(request.GET.get("page")), q=q, status=status,
                   statuses=Order.STATUS_CHOICES)
    elif tab == "reviews":
        show = request.GET.get("show", "pending")
        qs = Review.objects.all()
        if show == "pending":
            qs = qs.filter(is_published=False)
        elif show == "published":
            qs = qs.filter(is_published=True)
        ctx.update(page=Paginator(qs, 15).get_page(request.GET.get("page")), show=show,
                   published_count=Review.objects.filter(is_published=True).count(),
                   all_count=Review.objects.count())
    elif tab == "delivery":
        ctx.update(rates=DeliveryRate.objects.select_related("category"),
                   rate_form=bound.get("rate_form") or DeliveryRateForm())
    elif tab == "slides":
        slide = get_object_or_404(HeroSlide, pk=edit) if edit and edit != "new" else None
        slides = list(HeroSlide.objects.all())
        for s in slides:
            s.fit = image_fit(s.image, 1920, 1080, 1280, 720)
        ctx.update(slides=slides, slide=slide,
                   slide_form=bound.get("slide_form") or SlideForm(instance=slide))
    elif tab == "settings":
        ctx.update(settings_form=bound.get("settings_form") or StoreSettingsForm(instance=site),
                   password_form=bound.get("password_form") or PasswordChangeForm(user))
    return render(request, "dashboard.html", ctx)
