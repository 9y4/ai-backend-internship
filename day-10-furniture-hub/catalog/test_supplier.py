from unittest.mock import patch

import requests
from rest_framework.test import APITestCase

from .models import Category, Product


class SupplierTests(APITestCase):
    def setUp(self):
        category = Category.objects.create(name="Office")
        chair = Product.objects.create(name="Chair", category=category, price=450, stock=5)
        self.product_id = chair.pk
        self.url = f"/api/products/{chair.pk}/supplier/"

    @patch("catalog.services.requests.get")
    def test_supplier_has_zero_stock(self, get):
        get.return_value.status_code = 200
        get.return_value.json.return_value = {"stock": 0}
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data, {"name": "Chair", "supplier_stock": 0})
        self.assertEqual(get.call_args.kwargs["timeout"], 2)

    @patch("catalog.services.requests.get")
    def test_timeout(self, get):
        get.side_effect = requests.Timeout()
        self.assertEqual(self.client.get(self.url).status_code, 504)
        self.assertEqual(self.client.get("/api/products/").status_code, 200)
        self.assertEqual(get.call_count, 1)

    @patch("catalog.services.requests.get")
    def test_unknown_product(self, get):
        get.return_value.status_code = 404
        self.assertEqual(self.client.get(self.url).status_code, 404)

    @patch("catalog.services.requests.get")
    def test_bad_stock(self, get):
        get.return_value.status_code = 200
        get.return_value.json.return_value = {"stock": -2}
        self.assertEqual(self.client.get(self.url).status_code, 502)

    @patch("catalog.services.requests.get")
    def test_supplier_offline(self, get):
        get.side_effect = requests.ConnectionError()
        self.assertEqual(self.client.get(self.url).status_code, 502)

    @patch("catalog.services.requests.get")
    def test_invalid_supplier_json(self, get):
        get.return_value.status_code = 200
        get.return_value.json.side_effect = ValueError("Invalid JSON")
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, 502)
        self.assertEqual(response.data["detail"], "Could not read the supplier response.")

    @patch("catalog.services.requests.get")
    def test_supplier_server_error(self, get):
        get.return_value.status_code = 500
        get.return_value.raise_for_status.side_effect = requests.HTTPError()
        self.assertEqual(self.client.get(self.url).status_code, 502)

    @patch("catalog.services.requests.get")
    def test_timeout_log_includes_product_id(self, get):
        get.side_effect = requests.Timeout()
        with self.assertLogs("catalog.api_views", level="WARNING") as logs:
            response = self.client.get(self.url)
        self.assertEqual(response.status_code, 504)
        self.assertIn(f"Supplier timeout for product {self.product_id}", logs.output[0])
