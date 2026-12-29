from django.core.management import call_command
from rest_framework.test import APITestCase


class ProductFilterTests(APITestCase):
    url = "/api/products/"

    @classmethod
    def setUpTestData(cls):
        call_command("seed_products")

    def test_price_range_includes_both_limits(self):
        response = self.client.get(self.url, {"min_price": 450, "max_price": 800})
        self.assertEqual(response.status_code, 200)
        names = [item["name"] for item in response.data["results"]]
        self.assertEqual(names, ["Chair", "Table"])

    def test_combined_filters(self):
        response = self.client.get(self.url, {
            "category": "office", "min_price": 400, "max_price": 1000, "available": "true"
        })
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Chair")

    def test_out_of_stock(self):
        response = self.client.get(self.url, {"available": "false"})
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Desk")

    def test_invalid_filters(self):
        for params in [
            {"min_price": -1},
            {"min_price": 700, "max_price": 300},
            {"max_price": "unknown"},
            {"available": "sometimes"},
        ]:
            with self.subTest(params=params):
                self.assertEqual(self.client.get(self.url, params).status_code, 400)

    def test_pages_keep_the_category_filter(self):
        first = self.client.get(self.url, {"category": "Office"}).data
        self.assertEqual(first["count"], 3)
        self.assertEqual(len(first["results"]), 2)
        self.assertIsNone(first["previous"])
        self.assertIn("category=Office", first["next"])

        second = self.client.get(first["next"]).data
        self.assertEqual(second["results"][0]["name"], "Shelf")
        self.assertIsNone(second["next"])
        self.assertIsNotNone(second["previous"])

    def test_empty_results(self):
        response = self.client.get(self.url, {"max_price": 0})
        self.assertEqual(response.data, {
            "count": 0, "next": None, "previous": None, "results": []
        })

    def test_office_items_in_stock(self):
        response = self.client.get(self.url, {"category": "Office", "available": "true"})
        self.assertEqual(response.status_code, 200)
        names = [item["name"] for item in response.data["results"]]
        self.assertEqual(names, ["Chair", "Shelf"])

    def test_page_past_the_last_result(self):
        response = self.client.get(self.url, {"category": "Office", "page": 3})
        self.assertEqual(response.status_code, 404)
