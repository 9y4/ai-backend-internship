from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Add sample furniture without changing existing products."

    @transaction.atomic
    def handle(self, *args, **options):
        products = [
            ("Sofa", "Living Room", 1500),
            ("Chair", "Office", 450),
            ("Table", "Living Room", 800),
        ]

        added = 0
        for name, category_name, price in products:
            category, _ = Category.objects.get_or_create(name=category_name)
            _, created = Product.objects.get_or_create(
                name=name, category=category, defaults={"price": price}
            )
            if created:
                added += 1

        self.stdout.write(f"Products added: {added}")
