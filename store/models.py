from django.db import models
from django.utils.crypto import get_random_string


class SiteSettings(models.Model):
    """Single row of store-wide settings, editable from the dashboard."""

    store_name = models.CharField(max_length=100, default="Nahal Honey")
    # ---- contact (shown in the top bar, footer, WhatsApp button and Organization schema)
    phone = models.CharField(max_length=30, default="0300 0000000")
    phone_2 = models.CharField(max_length=30, blank=True)
    whatsapp = models.CharField(
        max_length=20, default="923000000000",
        help_text="International format, digits only, e.g. 923001234567")
    email = models.EmailField(default="info@nahalhoney.com")
    address = models.CharField(max_length=255, default="Peshawar, Pakistan")
    support_hours = models.CharField(max_length=120, blank=True, help_text="e.g. Mon–Sat, 10am–7pm")
    facebook = models.URLField(blank=True)
    instagram = models.URLField(blank=True)
    tiktok = models.URLField(blank=True)
    # ---- SEO for the website (browser tab title + Google snippet)
    home_seo_title = models.CharField(
        max_length=70, default="Nahal Honey Pakistan | Explore Honey & Shop Online",
        help_text="Shown in the browser tab and as the Google result title (~60 characters).")
    home_meta_description = models.CharField(
        max_length=170, default="Browse Nahal Honey's Sidr and Acacia honey selections. "
                                "See available jar sizes and prices and order online with Cash on Delivery.",
        help_text="Shown under the title in Google results (~155 characters).")
    default_delivery_charge = models.PositiveIntegerField(
        default=150, help_text="PKR, charged when no category/weight rate is higher.")
    free_delivery_over = models.PositiveIntegerField(
        default=10000, help_text="PKR order subtotal for free delivery. 0 = never free.")
    happy_customers = models.CharField(
        max_length=20, blank=True, help_text="e.g. 5,000+ — shown on the home page when filled in.")
    rating = models.CharField(
        max_length=10, blank=True, help_text="e.g. 4.9/5 — shown on the home page when filled in.")

    class Meta:
        verbose_name = verbose_name_plural = "Site settings"

    def __str__(self):
        return self.store_name

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)


class Category(models.Model):
    name = models.CharField(max_length=80, unique=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=150)
    urdu_name = models.CharField(max_length=150, blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/")
    image_alt = models.CharField(max_length=160, blank=True,
                                 help_text="Describe the photo for Google and screen readers, e.g. 'Nahal Sidr Honey 1kg jar'.")
    # ---- verified product facts (shown in Quick View only when filled in)
    ingredients = models.CharField(max_length=255, blank=True)
    floral_source = models.CharField(max_length=160, blank=True)
    origin = models.CharField(max_length=160, blank=True)
    storage = models.CharField(max_length=255, blank=True)
    display_order = models.PositiveIntegerField(
        default=0, help_text="Smaller numbers appear first. 0 = after numbered products.")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["display_order", "-created_at"]

    def __str__(self):
        return self.name

    @property
    def alt(self):
        return self.image_alt or f"{self.name} jar by Nahal Honey"

    @property
    def facts(self):
        return [(label, value) for label, value in (
            ("Ingredients", self.ingredients), ("Floral source", self.floral_source),
            ("Origin", self.origin), ("Storage", self.storage)) if value]


class ProductVariant(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="variants")
    weight = models.CharField(max_length=50, help_text="e.g. 250g, 500g, 1kg")
    price = models.PositiveIntegerField(help_text="Selling price in PKR")
    old_price = models.PositiveIntegerField(
        null=True, blank=True, help_text="Optional crossed-out price in PKR")
    out_of_stock = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return f"{self.product.name} – {self.weight}"

    @property
    def is_on_sale(self):
        return bool(self.old_price and self.old_price > self.price)


class DeliveryRate(models.Model):
    """Delivery charge for a category + weight (the highest matching rate in a cart applies)."""

    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="delivery_rates")
    weight = models.CharField(max_length=50, help_text="Must match the variant weight, e.g. 1kg")
    charge = models.PositiveIntegerField(help_text="PKR")

    class Meta:
        ordering = ["category__display_order", "weight"]
        unique_together = [("category", "weight")]

    def __str__(self):
        return f"{self.category} {self.weight}: Rs {self.charge}"


def _order_number():
    """Placeholder until the order is saved; Order.save() then sets NH-00001, NH-00002, ..."""
    return "TMP-" + get_random_string(12)


class Order(models.Model):
    STATUS_PENDING = "pending"
    STATUS_PROCESSING = "processing"
    STATUS_DELIVERED = "delivered"
    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_PROCESSING, "Processing"),
        (STATUS_DELIVERED, "Delivered"),
    ]

    order_number = models.CharField(max_length=20, unique=True, default=_order_number, editable=False)
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    city = models.CharField(max_length=80)
    address = models.CharField(max_length=255)
    subtotal = models.PositiveIntegerField(default=0)
    delivery_charge = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.order_number

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        # Order number comes from the database ID, so it is sequential and never repeats: NH-00001, NH-00002, ...
        if self.order_number.startswith("TMP-"):
            self.order_number = f"NH-{self.pk:05d}"
            Order.objects.filter(pk=self.pk).update(order_number=self.order_number)


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    variant = models.ForeignKey(ProductVariant, on_delete=models.SET_NULL, null=True, blank=True)
    product_name = models.CharField(max_length=150)
    weight = models.CharField(max_length=50)
    unit_price = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} × {self.product_name} ({self.weight})"

    @property
    def line_total(self):
        return self.unit_price * self.quantity


class HeroSlide(models.Model):
    title = models.CharField(max_length=120)
    description = models.CharField(max_length=300, blank=True, default="")
    image = models.ImageField(upload_to="slides/")
    display_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "id"]

    def __str__(self):
        return self.title


class Review(models.Model):
    """Customer review submitted on the website; shown only after the admin publishes it."""

    name = models.CharField(max_length=80)
    city = models.CharField(max_length=80, blank=True)
    rating = models.PositiveSmallIntegerField(default=5)
    text = models.TextField(max_length=1000)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} ({self.rating}★)"


class StoredFile(models.Model):
    """A picture uploaded on the live site, kept in the database (see store/storage.py)."""

    name = models.CharField(max_length=255, unique=True)
    content = models.BinaryField()
    size = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        self.size = len(self.content or b"")
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


def delivery_charge_for(lines, subtotal, settings=None):
    """Same rule as the storefront cart: free over the threshold, otherwise the
    highest of the default charge and any matching category+weight rate."""
    settings = settings or SiteSettings.load()
    if not lines or (settings.free_delivery_over and subtotal >= settings.free_delivery_over):
        return 0
    rates = {(r.category_id, r.weight.strip().lower()): r.charge for r in DeliveryRate.objects.all()}
    charge = settings.default_delivery_charge
    for line in lines:
        charge = max(charge, rates.get((line["category_id"], line["weight"].strip().lower()), 0))
    return charge
