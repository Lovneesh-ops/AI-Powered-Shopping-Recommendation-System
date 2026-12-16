import tempfile
import unittest
from pathlib import Path

from data_processing import load_products, filter_by_category, format_product
from evaluation import precision_recall_at_k
from recommendation import ShoppingRecommender, tokenize

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "products.csv"


class DataProcessingTests(unittest.TestCase):
    def test_loads_all_15_products(self):
        self.assertEqual(len(load_products(DATA_FILE)), 15)

    def test_prices_are_numeric_and_non_negative(self):
        products = load_products(DATA_FILE)
        self.assertTrue(all(isinstance(p["price"], float) and p["price"] >= 0
                            for p in products))

    def test_category_filter_is_case_insensitive(self):
        products = load_products(DATA_FILE)
        self.assertEqual(
            {p["product_id"] for p in filter_by_category(products, "books")},
            {"P007", "P008", "P009"}
        )

    def test_invalid_and_negative_price_rows_are_skipped(self):
        csv_text = (
            "product_id,name,category,description,price,tags\n"
            "A,Valid,Home,Valid item,10.50,home\n"
            "B,Bad,Home,Bad item,not-a-price,home\n"
            "C,Negative,Home,Negative item,-2,home\n"
        )
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "products.csv"
            path.write_text(csv_text, encoding="utf-8")
            products = load_products(path)
        self.assertEqual([p["product_id"] for p in products], ["A"])

    def test_missing_required_column_raises_value_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.csv"
            path.write_text("product_id,name,price\nA,Item,10\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_products(path)

    def test_format_product_contains_name_and_price(self):
        product = {"name": "Sample", "category": "Home",
                   "price": 12.5, "description": "Example"}
        self.assertIn("Sample", format_product(product))
        self.assertIn("$12.50", format_product(product))


class RecommendationTests(unittest.TestCase):
    def setUp(self):
        self.products = load_products(DATA_FILE)
        self.engine = ShoppingRecommender(self.products)

    def test_tokenize_normalises_text(self):
        self.assertEqual(tokenize("Wireless-Audio! 2026"),
                         ["wireless", "audio", "2026"])

    def test_empty_preferences_return_empty_list(self):
        self.assertEqual(self.engine.recommend([], []), [])

    def test_electronics_preferences_produce_ranked_results(self):
        results = self.engine.recommend(["Electronics"], ["wireless", "audio"])
        self.assertTrue(results)
        self.assertLessEqual(len(results), 5)
        self.assertEqual(results[0]["product_id"], "P001")
        self.assertTrue(all(results[i]["score"] >= results[i + 1]["score"]
                            for i in range(len(results) - 1)))

    def test_budget_excludes_overpriced_products(self):
        results = self.engine.recommend(
            ["Electronics"], ["wireless", "audio"], max_price=40, top_n=10
        )
        self.assertTrue(all(item["price"] <= 40 for item in results))

    def test_top_n_zero_returns_empty_list(self):
        self.assertEqual(
            self.engine.recommend(["Books"], ["programming"], top_n=0), []
        )


class EvaluationTests(unittest.TestCase):
    def test_precision_and_recall_at_k(self):
        precision, recall = precision_recall_at_k(["A", "B", "C"], {"A", "C", "D"}, 2)
        self.assertEqual(precision, 0.5)
        self.assertAlmostEqual(recall, 1 / 3)

    def test_empty_recommendations_return_zero_metrics(self):
        self.assertEqual(precision_recall_at_k([], {"A"}, 5), (0.0, 0.0))


if __name__ == "__main__":
    unittest.main()
