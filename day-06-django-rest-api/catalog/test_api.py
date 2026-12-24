from rest_framework.test import APITestCase
from .models import Category, Product


class ProductAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Office")
        self.product = Product.objects.create(
            name="Chair", price=450, stock=5,
            category=self.category
        )

    def test_list(self):
        response = self.client.get("/api/products/")
        self.assertEqual(response.status_code, 200)

    def test_invalid_product(self):
        response = self.client.post("/api/products/", {
            "name": "", "price": -10, "stock": -1,
            "category": self.category.pk
        }, format="json")
        self.assertEqual(response.status_code, 400)

    def test_update(self):
        response = self.client.patch(
            f"/api/products/{self.product.pk}/",
            {"stock": 8}, format="json"
        )
        self.assertEqual(response.status_code, 200)

    def test_delete(self):
        response = self.client.delete(
            f"/api/products/{self.product.pk}/"
        )
        self.assertEqual(response.status_code, 204)
