"""Load (or remove) TEST products into the local store from the test_seed/ folder.

    python manage.py seed_test_products           # add the test products
    python manage.py seed_test_products --remove  # take them out again

test_seed/products.json holds the product list ({"data": [...]}: name, urduName, category,
description, image, order, variants[weight, price, oldPrice, outOfStock]) and
test_seed/images/<_id>.<ext> the pictures. The folder is kept off GitHub. What was added is
remembered in test_seed/loaded.json, so --remove deletes only those products, their pictures
and the categories this command created; your own products are never touched.
"""
import json
import os

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from store.models import Category, Product, ProductVariant

SEED_DIR = settings.BASE_DIR / "test_seed"
LOADED = SEED_DIR / "loaded.json"


class Command(BaseCommand):
    help = "Add the test products from test_seed/ to the store, or remove them with --remove."

    def add_arguments(self, parser):
        parser.add_argument("--remove", action="store_true", help="Remove the test products again.")

    def handle(self, *args, remove=False, **options):
        if remove:
            return self.remove()
        if LOADED.exists():
            raise CommandError("Test products are already loaded. Run with --remove first.")
        source = SEED_DIR / "products.json"
        if not source.exists():
            raise CommandError(f"{source} not found.")
        items = json.loads(source.read_text(encoding="utf-8"))["data"]

        loaded = {"products": [], "categories": []}
        with transaction.atomic():
            for it in items:
                cat = Category.objects.filter(name=it["category"]).first()
                if cat is None:
                    cat = Category.objects.create(name=it["category"], display_order=10 + len(loaded["categories"]))
                    loaded["categories"].append(cat.pk)
                p = Product(name=it["name"][:150], urdu_name=(it.get("urduName") or "")[:150], category=cat,
                            description=it.get("description") or "", display_order=it.get("order") or 0,
                            image_alt=f"{it['name']} (test product)"[:160])
                ext = os.path.splitext(it.get("image") or "")[1] or ".jpg"
                picture = SEED_DIR / "images" / f"{it['_id']}{ext}"
                if not picture.exists():
                    raise CommandError(f"Picture missing: {picture}")
                with picture.open("rb") as fh:
                    p.image.save(f"test_{it['_id']}{ext}", File(fh), save=False)
                p.save()
                for i, v in enumerate(it.get("variants") or []):
                    old = v.get("oldPrice")
                    ProductVariant.objects.create(
                        product=p, weight=str(v["weight"])[:50], price=int(v["price"]),
                        old_price=int(old) if old and int(old) > int(v["price"]) else None,
                        out_of_stock=bool(v.get("outOfStock")), display_order=i)
                loaded["products"].append(p.pk)
        LOADED.write_text(json.dumps(loaded), encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(
            f"Added {len(loaded['products'])} test products and {len(loaded['categories'])} categories."))

    def remove(self):
        if not LOADED.exists():
            raise CommandError("No test products are loaded.")
        loaded = json.loads(LOADED.read_text(encoding="utf-8"))
        with transaction.atomic():
            products = Product.objects.filter(pk__in=loaded["products"])
            n = products.count()
            for p in products:
                if p.image:
                    p.image.delete(save=False)
            products.delete()
            cats = Category.objects.filter(pk__in=loaded["categories"], products__isnull=True)
            c = cats.count()
            cats.delete()
        LOADED.unlink()
        self.stdout.write(self.style.SUCCESS(f"Removed {n} test products and {c} categories."))
