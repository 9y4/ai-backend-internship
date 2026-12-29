from django.core.management.base import BaseCommand

from catalog.models import Category, Product


class Command(BaseCommand):
    help = "Add sample furniture for trying the filters."

    def handle(self, *args, **options):
        products = [
            ("Chair", "Office", 450, 10),
            ("Sofa", "Living Room", 1500, 5),
            ("Desk", "Office", 900, 0),
            ("Table", "Living Room", 800, 3),
            ("Shelf", "Office", 350, 4),
        ]
        for name, room, price, stock in products:
            category, _ = Category.objects.get_or_create(name=room)
            Product.objects.get_or_create(
                name=name, category=category, defaults={"price": price, "stock": stock}
            )
        self.stdout.write("Sample products ready.")
