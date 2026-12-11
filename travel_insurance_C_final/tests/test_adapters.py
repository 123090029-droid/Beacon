import unittest

from services.adapters import analyze_trip, get_products, create_order


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.trip = {
            "departure": "Shenzhen", "destination": "Harbin",
            "start_date": "2027-01-01", "end_date": "2027-01-05",
            "transport": ["Flight"], "activities": ["Skiing"], "budget": 100,
        }

    def test_demo_risk_analysis(self):
        result = analyze_trip(self.trip)
        self.assertTrue(result["risks"])
        self.assertIn("Ski Insurance", result["needs"])
        self.assertIn("Flight Delay Insurance", result["needs"])

    def test_demo_products(self):
        products = get_products()
        self.assertTrue(products)
        self.assertTrue(all("id" in item and "price" in item for item in products))

    def test_demo_order(self):
        products = get_products(["Ski Insurance"])[:1]
        order = create_order(products, self.trip)
        self.assertIn("order_id", order)
        self.assertIn("policy_id", order)
        self.assertEqual(len(order["products"]), 1)


if __name__ == "__main__":
    unittest.main()
