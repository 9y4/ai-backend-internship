from django.contrib.auth import get_user_model
from django.test import TestCase

from .forms import ProductForm
from .models import Category, Product


class ProductFormTests(TestCase):
    def setUp(self):
        category = Category.objects.create(name="Office")
        self.data = {"name": "Chair", "price": 450, "stock": 5, "category": category.pk}

    def test_invalid_product(self):
        form = ProductForm(data={**self.data, "name": " ", "price": -10, "stock": -1})
        self.assertFalse(form.is_valid())
        for field in ["name", "price", "stock"]:
            self.assertIn(field, form.errors)

    def test_guest_cannot_use_the_write_forms(self):
        chair = Product.objects.create(name="Chair", price=450, stock=5,
                                       category_id=self.data["category"])
        for path in ["/products/new/", f"/products/{chair.pk}/edit/",
                     f"/products/{chair.pk}/delete/"]:
            response = self.client.post(path, {**self.data, "stock": 9})
            self.assertRedirects(response, f"/api-auth/login/?next={path}",
                                 fetch_redirect_response=False)
        chair.refresh_from_db()
        self.assertEqual(chair.stock, 5)
        self.assertEqual(Product.objects.count(), 1)

    def test_user_can_create_and_delete(self):
        user = get_user_model().objects.create_user(username="tester")
        self.client.force_login(user)
        response = self.client.post("/products/new/", self.data)
        chair = Product.objects.get(name="Chair")
        self.assertRedirects(response, f"/products/{chair.pk}/")
        self.client.post(f"/products/{chair.pk}/delete/")
        self.assertFalse(Product.objects.exists())
