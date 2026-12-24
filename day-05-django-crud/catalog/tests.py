from django.test import TestCase
from .forms import ProductForm
from .models import Category, Product


class ProductTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Office")

    def test_invalid_product(self):
        form = ProductForm(data={
            "name": "", "price": -10, "stock": -1,
            "category": self.category.pk
        })
        self.assertFalse(form.is_valid())
        for field in ["name", "price", "stock"]:
            self.assertIn(field, form.errors)

    def test_create_and_delete(self):
        response = self.client.post("/products/new/", {
            "name": "Chair", "price": 450, "stock": 5,
            "category": self.category.pk
        })
        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(name="Chair")
        self.client.post(f"/products/{product.pk}/delete/")
        self.assertFalse(Product.objects.exists())
