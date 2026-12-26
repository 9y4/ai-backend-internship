from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .models import Category, Product


class ProductAPITests(APITestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="tester")
        category = Category.objects.create(name="Office")
        self.chair = Product.objects.create(
            name="Chair", price=450, stock=5, category=category
        )
        self.list_url = "/api/products/"
        self.detail_url = f"{self.list_url}{self.chair.pk}/"
        self.desk = {
            "name": "Desk", "price": "900.00", "stock": 3, "category": category.pk
        }

    def test_guest_can_read_products(self):
        products = self.client.get(self.list_url)
        detail = self.client.get(self.detail_url)
        self.assertEqual(products.status_code, 200)
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(products.data["results"][0]["name"], "Chair")
        self.assertEqual(detail.data["name"], "Chair")

    def test_guest_cannot_change_products(self):
        create = self.client.post(self.list_url, self.desk, format="json")
        edit = self.client.patch(self.detail_url, {"stock": 8}, format="json")
        delete = self.client.delete(self.detail_url)
        self.assertEqual(create.status_code, 403)
        self.assertEqual(edit.status_code, 403)
        self.assertEqual(delete.status_code, 403)
        self.chair.refresh_from_db()
        self.assertEqual(self.chair.stock, 5)
        self.assertEqual(Product.objects.count(), 1)

    def test_user_can_add_a_product(self):
        self.client.force_login(self.user)
        response = self.client.post(self.list_url, self.desk, format="json")
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Product.objects.filter(name="Desk").exists())

    def test_user_can_update_stock(self):
        self.client.force_login(self.user)
        response = self.client.patch(self.detail_url, {"stock": 8}, format="json")
        self.assertEqual(response.status_code, 200)
        self.chair.refresh_from_db()
        self.assertEqual(self.chair.stock, 8)

    def test_user_can_delete_a_product(self):
        self.client.force_login(self.user)
        response = self.client.delete(self.detail_url)
        self.assertEqual(response.status_code, 204)
        self.assertFalse(Product.objects.exists())

    def test_invalid_price_after_login(self):
        self.client.force_login(self.user)
        self.desk["price"] = "0.00"
        response = self.client.post(self.list_url, self.desk, format="json")
        self.assertEqual(response.status_code, 400)
        self.assertIn("price", response.data)
