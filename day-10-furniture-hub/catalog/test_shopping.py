from django.contrib.auth import get_user_model
from django.core.management import call_command
from rest_framework.test import APITestCase

from .models import Category, Product


class ShoppingTests(APITestCase):
    url = "/api/recommendations/"

    @classmethod
    def setUpTestData(cls):
        call_command("seed_products")

    def test_guest_can_search_by_part_of_a_name(self):
        response = self.client.get("/api/products/", {
            "search": "HAI", "category": "office", "available": "true"
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Chair")

    def test_exact_budget_and_category(self):
        response = self.client.get(self.url, {"budget": "450.00", "category": "Office"})
        self.assertEqual(response.status_code, 200)
        names = [item["name"] for item in response.data["results"]]
        self.assertEqual(names, ["Chair", "Shelf"])

    def test_out_of_stock_and_expensive_products_are_skipped(self):
        first = self.client.get(self.url, {"budget": 1000}).data
        self.assertEqual(first["count"], 3)
        self.assertEqual([p["name"] for p in first["results"]], ["Table", "Chair"])
        self.assertIn("budget=1000", first["next"])
        second = self.client.get(first["next"]).data
        self.assertEqual([p["name"] for p in second["results"]], ["Shelf"])

    def test_no_match_under_budget(self):
        response = self.client.get(self.url, {"budget": "349.99"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"], [])

    def test_invalid_budget(self):
        for params in [{}, {"budget": "abc"}, {"budget": 0}, {"budget": -1}]:
            with self.subTest(params=params):
                response = self.client.get(self.url, params)
                self.assertEqual(response.status_code, 400)
                self.assertIn("budget", response.data)

    def test_stock_update_changes_public_recommendations(self):
        chair = Product.objects.get(name="Chair")
        self.client.force_login(get_user_model().objects.create_user(username="tester"))
        update = self.client.patch(
            f"/api/products/{chair.pk}/", {"stock": 0}, format="json"
        )
        self.assertEqual(update.status_code, 200)
        self.client.logout()
        response = self.client.get(self.url, {"budget": 500, "category": "Office"})
        self.assertEqual([p["name"] for p in response.data["results"]], ["Shelf"])


class CategoryTests(APITestCase):
    def setUp(self):
        self.office = Category.objects.create(name="Office")
        self.url = f"/api/categories/{self.office.pk}/"

    def test_guest_can_only_read_categories(self):
        self.assertEqual(self.client.get("/api/categories/").status_code, 200)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        create = self.client.post("/api/categories/", {"name": "Bedroom"}, format="json")
        edit = self.client.patch(self.url, {"name": "Garden"}, format="json")
        self.assertEqual(create.status_code, 403)
        self.assertEqual(edit.status_code, 403)
        self.assertEqual(self.client.delete(self.url).status_code, 403)

    def test_user_can_manage_an_empty_category(self):
        self.client.force_login(get_user_model().objects.create_user(username="tester"))
        created = self.client.post("/api/categories/", {"name": "Garden"}, format="json")
        self.assertEqual(created.status_code, 201)
        url = f"/api/categories/{created.data['id']}/"
        updated = self.client.patch(url, {"name": "Outdoor"}, format="json")
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data["name"], "Outdoor")
        self.assertEqual(self.client.delete(url).status_code, 204)

    def test_deleting_a_category_with_products_is_blocked(self):
        Product.objects.create(category=self.office, name="Chair", price=450, stock=5)
        self.client.force_login(get_user_model().objects.create_user(username="tester"))
        self.assertEqual(self.client.delete(self.url).status_code, 400)
        self.assertTrue(Product.objects.filter(category=self.office).exists())
