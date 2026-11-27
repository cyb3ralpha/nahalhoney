import json
import shutil
import tempfile

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings

from .models import (Category, DeliveryRate, HeroSlide, Order, Product, ProductVariant, Review,
                     SiteSettings)

PIXEL = (b"GIF89a\x01\x00\x01\x00\x80\x00\x00\x00\x00\x00\xff\xff\xff!\xf9\x04\x01\x00\x00\x00"
         b"\x00,\x00\x00\x00\x00\x01\x00\x01\x00\x00\x02\x02D\x01\x00;")
TMP_MEDIA = tempfile.mkdtemp()


def gif(name="a.gif"):
    return SimpleUploadedFile(name, PIXEL, content_type="image/gif")


@override_settings(MEDIA_ROOT=TMP_MEDIA)
class StoreTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TMP_MEDIA, ignore_errors=True)

    def setUp(self):
        s = SiteSettings.load()
        s.default_delivery_charge, s.free_delivery_over = 150, 10000
        s.save()
        self.cat = Category.objects.create(name="Honey")
        self.p = Product.objects.create(name="Sidr Honey", urdu_name="بیری", category=self.cat, image=gif())
        self.v500 = ProductVariant.objects.create(product=self.p, weight="500g", price=2000, old_price=2400)
        self.v1k = ProductVariant.objects.create(product=self.p, weight="1kg", price=3900)
        self.oos = ProductVariant.objects.create(product=self.p, weight="2kg", price=7000, out_of_stock=True)

    def order(self, items, **customer):
        data = {"full_name": "Ali Khan", "phone": "0300 1234567", "email": "",
                "address": "House 1", "city": "peshawar", **customer}
        return self.client.post("/api/orders/", json.dumps({"customer": data, "items": items}),
                                content_type="application/json")

    def act(self, action, **data):
        return self.client.post("/dashboard/", {"action": action, **data})

    # ---- storefront ----
    def test_single_page(self):
        HeroSlide.objects.create(title="Golden Goodness", description="d", image=gif())
        r = self.client.get("/")
        for text in ["Shop Our Varieties", "Our Roots", "What Our Customers", "Write a Review", "Return Policy",
                     "Golden Goodness", "Shopping Cart", "Confirm Order (Cash on Delivery)"]:
            self.assertContains(r, text)
        product = r.context["store"]["products"][0]
        self.assertEqual((product["name"], len(product["variants"]), product["variants"][0]["old"]),
                         ("Sidr Honey", 3, 2400))
        self.p.is_active = False
        self.p.save()
        self.assertEqual(self.client.get("/").context["store"]["products"], [])

    def test_seo_tags_schema_and_files(self):
        self.p.ingredients = "Honey"
        self.p.save()
        r = self.client.get("/")
        html = r.content.decode()
        self.assertIn("<title>Nahal Honey | Sidr (Beri), Phulai &amp; Palosa Honey Pakistan</title>", html)
        self.assertIn('<meta name="description" content="Buy Sidr (Beri), Phulai and Palosa honey online', html)
        self.assertIn('<link rel="canonical" href="http://testserver/">', html)
        self.assertIn('property="og:title"', html)
        self.assertIn("0313 9112119", html)  # contact details are fixed in index.html
        self.assertIn("wa.me/923139112119", html)
        schema = json.loads(html.split('<script type="application/ld+json">')[1].split("</script>")[0])
        types = [x["@type"] for x in schema]
        self.assertEqual(types[:2], ["Store", "WebSite"])
        self.assertEqual(schema[0]["address"]["addressLocality"], "Peshawar")
        self.assertEqual(html.count("<h1"), 1)  # one fixed, keyword-rich H1
        # prices are in the HTML itself (not only built by JavaScript)
        self.assertNotIn("price-table", html)  # the price list was removed; prices show in the shop
        self.assertIn("Rs 3,900 for 1kg", html)  # FAQ answer
        product_ld = next(x for x in schema if x["@type"] == "Product")
        self.assertEqual(product_ld["offers"][0]["priceCurrency"], "PKR")
        self.assertEqual([list(f) for f in r.context["store"]["products"][0]["facts"]], [["Ingredients", "Honey"]])
        for claim in ["100% raw", "Raw &amp; Pure", "Organic Grade", "No preservatives", "unprocessed"]:
            self.assertNotIn(claim, html)
        sm = self.client.get("/sitemap.xml").content.decode()
        self.assertIn("<loc>http://testserver/</loc>", sm)
        self.assertIn("<image:loc>http://testserver/media/", sm)
        robots = self.client.get("/robots.txt").content.decode()
        self.assertIn("Disallow: /dashboard/", robots)
        self.assertIn("Sitemap: http://testserver/sitemap.xml", robots)

    # ---- orders & delivery ----
    def test_order_prices_and_delivery(self):
        d = self.order([{"variant_id": self.v500.id, "qty": 2, "price": 1}]).json()
        o = Order.objects.get(order_number=d["order_number"])
        self.assertEqual(o.order_number, f"NH-{o.pk:05d}")  # sequential: NH-00001, NH-00002, ...
        self.assertEqual((o.subtotal, o.delivery_charge, o.total, o.city), (4000, 150, 4150, "Peshawar"))
        DeliveryRate.objects.create(category=self.cat, weight="1KG", charge=300)
        d = self.order([{"variant_id": self.v1k.id, "qty": 1}]).json()
        self.assertEqual(Order.objects.get(order_number=d["order_number"]).delivery_charge, 300)
        d = self.order([{"variant_id": self.v1k.id, "qty": 3}]).json()
        self.assertEqual(Order.objects.get(order_number=d["order_number"]).delivery_charge, 0)

    def test_order_validation(self):
        r = self.order([{"variant_id": self.v500.id, "qty": 1}], phone="12")
        self.assertIn("phone", r.json()["errors"])
        r = self.order([{"variant_id": self.oos.id, "qty": 1}])
        self.assertEqual(r.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)

    # ---- reviews ----
    def review(self, **data):
        return self.client.post("/api/reviews/", json.dumps(data), content_type="application/json")

    def test_review_moderation(self):
        r = self.review(name="Sara", city="Lahore", rating=4, text="Lovely thick Sidr honey, fast delivery.")
        self.assertTrue(r.json()["ok"])
        rv = Review.objects.get()
        self.assertFalse(rv.is_published)
        self.assertNotContains(self.client.get("/"), "Lovely thick Sidr honey")  # hidden until approved

        self.assertEqual(self.review(name="", rating=9, text="short").status_code, 400)
        self.review(name="Bot", rating=5, text="spam spam spam spam", website="http://spam")
        self.assertEqual(Review.objects.count(), 1)  # honeypot ignored silently

        User.objects.create_user("owner", password="pw-12345!", is_staff=True)
        self.client.login(username="owner", password="pw-12345!")
        self.assertContains(self.client.get("/dashboard/", {"tab": "reviews"}), "Lovely thick Sidr honey")
        self.act("publish_review", pk=rv.pk)
        page = self.client.get("/")
        self.assertContains(page, "Lovely thick Sidr honey")
        self.assertEqual((page.context["review_count"], page.context["review_avg"]), (1, 4.0))
        self.act("unpublish_review", pk=rv.pk)
        self.assertNotContains(self.client.get("/"), "Lovely thick Sidr honey")
        self.act("delete_review", pk=rv.pk)
        self.assertFalse(Review.objects.exists())

    # ---- dashboard ----
    def test_login(self):
        User.objects.create_user("owner", password="pw-12345!", is_staff=True)
        User.objects.create_user("customer", password="pw-12345!")
        self.assertContains(self.client.get("/dashboard/"), "Sign in")
        self.assertRedirects(self.client.get("/admin"), "/dashboard/")
        self.assertRedirects(self.client.get("/admin/"), "/dashboard/")
        self.client.post("/dashboard/", {"username": "customer", "password": "pw-12345!"})
        self.assertContains(self.client.get("/dashboard/"), "Sign in")  # not staff
        r = self.client.post("/dashboard/", {"username": "owner", "password": "pw-12345!"})
        self.assertRedirects(r, "/dashboard/")
        self.assertContains(self.client.get("/dashboard/"), "Recent orders")
        self.act("logout")
        self.assertContains(self.client.get("/dashboard/"), "Sign in")

    def test_dashboard(self):
        User.objects.create_user("owner", password="pw-12345!", is_staff=True)
        self.client.login(username="owner", password="pw-12345!")
        o = Order.objects.create(full_name="A", phone="0300", city="Lahore", address="x", total=100)
        for tab in ["overview", "products", "orders", "delivery", "slides", "settings"]:
            self.assertEqual(self.client.get("/dashboard/", {"tab": tab}).status_code, 200, tab)
        for q in ({"tab": "products", "edit": "new"}, {"tab": "products", "edit": self.p.pk},
                  {"tab": "slides", "edit": "new"}):
            self.assertEqual(self.client.get("/dashboard/", q).status_code, 200, q)

        self.act("order_status", pk=o.pk, status="delivered", next="/dashboard/?tab=orders")
        o.refresh_from_db()
        self.assertEqual(o.status, "delivered")

        # dashboard forms send a bare "?tab=..." as next — must redirect, not crash
        r = self.act("save_category", name="Dates", display_order=3, next="?tab=products")
        self.assertRedirects(r, "/dashboard/?tab=products", fetch_redirect_response=False)
        self.assertTrue(Category.objects.filter(name="Dates").exists())

        self.act("save_rate", category=self.cat.pk, weight="1kg", charge=250)
        self.act("save_rate", category=self.cat.pk, weight="1kg", charge=275)
        self.assertEqual(DeliveryRate.objects.get().charge, 275)

        r = self.act("save_product", pk="", name="Acacia Honey", urdu_name="", category=self.cat.pk,
                     display_order=2, description="", is_active="on", image=gif("b.gif"),
                     **{"v-TOTAL_FORMS": 2, "v-INITIAL_FORMS": 0, "v-MIN_NUM_FORMS": 1,
                        "v-MAX_NUM_FORMS": 1000, "v-0-weight": "500g", "v-0-price": 1200,
                        "v-0-display_order": 0, "v-1-weight": "1kg", "v-1-price": 2300,
                        "v-1-display_order": 1})
        self.assertEqual(r.status_code, 302)
        self.assertEqual(Product.objects.get(name="Acacia Honey").variants.count(), 2)

        # the editor's "In stock" switch posts out_of_stock as a hidden "True"/"False" value
        edit = self.client.get("/dashboard/", {"tab": "products", "edit": self.p.pk}).content.decode()
        self.assertIn('name="v-0-out_of_stock" value="False"', edit)
        acacia = Product.objects.get(name="Acacia Honey")
        v1, v2 = acacia.variants.order_by("display_order")
        r = self.act("save_product", pk=acacia.pk, name="Acacia Honey", urdu_name="", category=self.cat.pk,
                     display_order=2, description="", is_active="on",
                     **{"v-TOTAL_FORMS": 2, "v-INITIAL_FORMS": 2, "v-MIN_NUM_FORMS": 1, "v-MAX_NUM_FORMS": 1000,
                        "v-0-id": v1.pk, "v-0-weight": "500g", "v-0-price": 1200, "v-0-out_of_stock": "True",
                        "v-0-display_order": 0, "v-1-id": v2.pk, "v-1-weight": "1kg", "v-1-price": 2300,
                        "v-1-out_of_stock": "False", "v-1-display_order": 1})
        self.assertEqual(r.status_code, 302)
        v1.refresh_from_db(); v2.refresh_from_db()
        self.assertEqual((v1.out_of_stock, v2.out_of_stock), (True, False))

        r = self.act("save_product", pk="", name="", category=self.cat.pk, display_order=0,
                     **{"v-TOTAL_FORMS": 1, "v-INITIAL_FORMS": 0, "v-MIN_NUM_FORMS": 1,
                        "v-MAX_NUM_FORMS": 1000, "v-0-weight": "", "v-0-price": "", "v-0-display_order": 0})
        self.assertContains(r, "Please fix the errors below.")

        self.act("delete_category", pk=self.cat.pk)
        self.assertTrue(Category.objects.filter(pk=self.cat.pk).exists())  # still has products

        self.act("save_settings", default_delivery_charge=200,
                 free_delivery_over=8000, happy_customers="", rating="")
        self.assertEqual(SiteSettings.load().default_delivery_charge, 200)

        r = self.act("save_settings", next="https://evil.example.com/",
                     default_delivery_charge=200, free_delivery_over=8000, happy_customers="", rating="")
        self.assertEqual(r["Location"], "/dashboard/")  # unsafe redirect ignored
        home = self.client.get("/dashboard/")
        self.assertNotContains(home, "?tab=contact")  # contact info lives in index.html
        self.assertNotContains(home, "?tab=seo")  # so do the Google title and description

        self.act("delete_order", pk=o.pk)
        self.assertFalse(Order.objects.filter(pk=o.pk).exists())


DB_STORAGE = {"default": {"BACKEND": "store.storage.DatabaseStorage"},
              "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}}


class OnlineDataTests(TestCase):
    """The live (Vercel) site: store_data.json, the photos in media/ and pictures kept in the database."""

    def live_urls(self):
        """Load the URL list as it is with DEBUG off (pictures served by store.views.media_file)."""
        from importlib import reload
        from django.urls import clear_url_caches
        import nahalhoney.urls
        clear_url_caches()
        with self.settings(DEBUG=False):
            reload(nahalhoney.urls)
        self.addCleanup(lambda: (clear_url_caches(), reload(nahalhoney.urls)))

    def test_store_data_fixture_and_photos(self):
        from django.conf import settings
        from django.core.management import call_command
        call_command("loaddata", "store_data", verbosity=0)
        self.assertEqual(Product.objects.count(), 3)
        self.assertTrue(ProductVariant.objects.exists() and HeroSlide.objects.exists())
        for f in [p.image for p in Product.objects.all()] + [s.image for s in HeroSlide.objects.all()]:
            self.assertTrue((settings.MEDIA_ROOT / f.name).is_file(), f.name)
        self.live_urls()
        self.assertEqual(self.client.get("/media/" + Product.objects.first().image.name).status_code, 200)

    @override_settings(STORAGES=DB_STORAGE)
    def test_dashboard_upload_saved_in_database(self):
        from .models import StoredFile
        self.live_urls()
        User.objects.create_user("owner", password="pw-12345!", is_staff=True)
        self.client.login(username="owner", password="pw-12345!")
        cat = Category.objects.create(name="Honey")
        self.client.post("/dashboard/", {
            "action": "save_product", "pk": "", "name": "Sidr Honey", "urdu_name": "", "category": cat.pk,
            "display_order": 1, "description": "", "is_active": "on", "image": gif("new.gif"),
            "v-TOTAL_FORMS": 1, "v-INITIAL_FORMS": 0, "v-MIN_NUM_FORMS": 1, "v-MAX_NUM_FORMS": 1000,
            "v-0-weight": "1kg", "v-0-price": 4200, "v-0-display_order": 0})
        p = Product.objects.get()
        self.assertTrue(StoredFile.objects.filter(name=p.image.name).exists())
        r = self.client.get(p.image.url)
        self.assertEqual((r.status_code, r["Content-Type"]), (200, "image/gif"))
        self.assertEqual(b"".join(r.streaming_content), PIXEL)
        self.assertEqual(self.client.get("/dashboard/", {"tab": "products"}).status_code, 200)  # reads its size
        self.assertEqual(self.client.get("/media/products/sidr_1kg.jpg").status_code, 200)  # repo photo
        self.assertEqual(self.client.get("/media/../manage.py").status_code, 404)
        self.assertEqual(self.client.get("/media/products/missing.jpg").status_code, 404)
