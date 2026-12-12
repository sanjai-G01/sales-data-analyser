import tempfile
import unittest
from pathlib import Path

import pandas as pd

from sales_analyzer.analysis import load_and_clean_sales, summarize_sales


class SalesAnalysisTests(unittest.TestCase):
    def test_combines_cleans_and_summarizes_multiple_csv_files(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            folder = Path(temporary_directory)
            first = pd.DataFrame(
                [
                    {"date": "2025-01-03", "product": "Mug", "quantity": 2, "unit_price": 10, "city": "North"},
                    {"date": "2025-01-03", "product": "Mug", "quantity": 2, "unit_price": 10, "city": "North"},
                    {"date": "2025-01-04", "product": None, "quantity": 1, "unit_price": 5, "city": None},
                ]
            )
            second = pd.DataFrame(
                [
                    {"date": "2025-02-01", "product": "Notebook", "quantity": 3, "unit_price": 4, "city": "South"},
                    {"date": "not-a-date", "product": "Pen", "quantity": 1, "unit_price": 2, "city": "South"},
                    {"date": "2025-02-02", "product": "Pen", "quantity": None, "unit_price": 2, "city": "South"},
                ]
            )
            first.to_csv(folder / "part_1.csv", index=False)
            second.to_csv(folder / "part_2.csv", index=False)

            sales = load_and_clean_sales(sorted(folder.glob("*.csv")))
            monthly, products, cities = summarize_sales(sales)

            self.assertEqual(len(sales), 3)
            self.assertEqual(sales["revenue"].sum(), 37)
            self.assertIn("Unknown Product", sales["product"].tolist())
            self.assertIn("Unknown", sales["city"].tolist())
            self.assertEqual(monthly["month"].tolist(), ["2025-01", "2025-02"])
            self.assertEqual(products.iloc[0]["product"], "Notebook")
            self.assertEqual(cities.iloc[0]["city"], "North")

    def test_rejects_empty_file_list(self) -> None:
        with self.assertRaisesRegex(ValueError, "No CSV files"):
            load_and_clean_sales([])


if __name__ == "__main__":
    unittest.main()