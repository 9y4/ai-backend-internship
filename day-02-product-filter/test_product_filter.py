import unittest
from product_filter import filter_products


class TestProductFilter(unittest.TestCase):
    def setUp(self):
        self.products = [
            {"name": "Chair", "category": "Office", "price": 450, "available": True},
            {"name": "Desk", "category": "Office", "price": 900, "available": False}
        ]

    def test_category(self):
        self.assertEqual(len(filter_products(self.products, category="Office")), 2)

    def test_price(self):
        self.assertEqual(len(filter_products(self.products, max_price=500)), 1)

    def test_availability(self):
        self.assertEqual(len(filter_products(self.products, available=True)), 1)

    def test_invalid_price_range(self):
        with self.assertRaises(ValueError):
            filter_products(self.products, min_price=500, max_price=100)

    def test_negative_price(self):
        with self.assertRaises(ValueError):
            filter_products(self.products, min_price=-1)


if __name__ == "__main__":
    unittest.main()
