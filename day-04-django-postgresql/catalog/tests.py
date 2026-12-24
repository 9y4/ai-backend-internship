from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from .models import Category, Product


class SeedProductsTests(TestCase):
    def test_sample_products(self):
        call_command("seed_products", stdout=StringIO())
        products = Product.objects.values_list("name", "category__name", "price")
        self.assertCountEqual(products, [
            ("Sofa", "Living Room", 1500),
            ("Chair", "Office", 450),
            ("Table", "Living Room", 800),
        ])

    def test_running_again_keeps_my_changes(self):
        call_command("seed_products", stdout=StringIO())
        Product.objects.filter(name="Chair").update(price=500)
        call_command("seed_products", stdout=StringIO())

        self.assertEqual(Category.objects.count(), 2)
        self.assertEqual(Product.objects.count(), 3)
        self.assertEqual(Product.objects.get(name="Chair").price, 500)
