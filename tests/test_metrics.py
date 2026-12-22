import unittest

import pandas as pd

from sales_analytics.data import validate_orders
from sales_analytics.metrics import aggregate, annual_comparison, filter_orders, monthly_trend, summarize


class SalesAnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.orders = validate_orders(pd.DataFrame({
            "Order ID": ["A", "A", "B"], "Order Date": ["2023-01-01", "2023-01-01", "2024-02-01"],
            "Region": ["East", "East", "West"], "Category": ["Tech", "Office", "Tech"],
            "Sales": [100, 50, 300], "Profit": [20, -5, 30], "Quantity": [1, 2, 3],
        }))

    def test_weighted_margin_and_distinct_orders(self):
        kpi = summarize(self.orders)
        self.assertEqual((kpi.revenue, kpi.profit, kpi.orders, kpi.quantity), (450, 45, 2, 6))
        self.assertEqual(kpi.margin_pct, 10)

    def test_empty_filter_result(self):
        result = summarize(filter_orders(self.orders, regions=["Unknown"]))
        self.assertEqual(result.orders, 0)
        self.assertIsNone(result.margin_pct)

    def test_combined_filters(self):
        self.assertEqual(len(filter_orders(self.orders, years=[2023], categories=["Tech"])), 1)

    def test_aggregation_and_trend(self):
        self.assertEqual(aggregate(self.orders, "Region").iloc[0]["Region"], "West")
        self.assertEqual(monthly_trend(self.orders)["Revenue"].tolist(), [150, 300])

    def test_yoy(self):
        self.assertEqual(annual_comparison(self.orders).iloc[1]["Revenue YoY (%)"], 100)

    def test_nonconsecutive_yoy_is_undefined(self):
        data = self.orders.copy()
        data.loc[2, "Order Date"] = pd.Timestamp("2025-02-01")
        self.assertTrue(pd.isna(annual_comparison(data).iloc[1]["Revenue YoY (%)"]))

    def test_missing_required_column(self):
        with self.assertRaisesRegex(ValueError, "Missing required"):
            validate_orders(self.orders.drop(columns="Profit"))

    def test_invalid_numeric(self):
        data = self.orders.copy()
        data["Profit"] = ["bad", 1, 2]
        with self.assertRaisesRegex(ValueError, "invalid"):
            validate_orders(data)

    def test_duplicate_row_id(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            validate_orders(self.orders.assign(**{"Row ID": [1, 1, 2]}))


if __name__ == "__main__":
    unittest.main()
