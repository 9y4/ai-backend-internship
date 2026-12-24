from django.core.management.base import BaseCommand
from catalog.models import Category, Product


class Command(BaseCommand):
    def handle(self, *args, **options):
        office, _ = Category.objects.get_or_create(name="Office")
        living, _ = Category.objects.get_or_create(name="Living Room")
        Product.objects.get_or_create(
            name="Chair", category=office,
            defaults={"price": 450, "stock": 10}
        )
        Product.objects.get_or_create(
            name="Sofa", category=living,
            defaults={"price": 1500, "stock": 5}
        )
        self.stdout.write("Sample products ready.")
