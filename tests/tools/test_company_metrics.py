import unittest

import pandas as pd

from tools.company_metrics import CompanyMetrics


class TestCompanyMetrics(unittest.TestCase):
    def test_calculates_snapshot_metrics_and_returns_none_for_missing_values(self) -> None:
        data = pd.DataFrame(
            [
                {
                    "cash": 20.0,
                    "current_assets": 100.0,
                    "inventory": 25.0,
                    "current_liabilities": 50.0,
                    "assets": 500.0,
                    "liabilities": 300.0,
                    "debt": 120.0,
                    "equity": 200.0,
                    "revenue": 400.0,
                    "gross_profit": 160.0,
                    "operating_income": 80.0,
                    "net_income": 40.0,
                    "ebit": 70.0,
                    "ebitda": 90.0,
                    "interest_expense": 10.0,
                    "free_cash_flow": 30.0,
                    "working_capital": 50.0,
                    "operating_cash_flow": 60.0,
                }
            ]
        )

        metrics = CompanyMetrics().calculate_metrics(data)

        self.assertEqual(metrics["current_ratio"], 2.0)
        self.assertEqual(metrics["quick_ratio"], 1.5)
        self.assertEqual(metrics["cash_ratio"], 0.4)
        self.assertEqual(metrics["gross_margin"], 0.4)
        self.assertEqual(metrics["interest_coverage"], 7.0)
        self.assertEqual(metrics["retained_earnings_to_assets"], None)

    def test_requires_single_snapshot_row(self) -> None:
        with self.assertRaises(ValueError):
            CompanyMetrics().calculate_metrics(pd.DataFrame([{}, {}]))


if __name__ == "__main__":
    unittest.main()

