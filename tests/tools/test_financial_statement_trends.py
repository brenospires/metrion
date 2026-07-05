import unittest

import pandas as pd

from tools.financial_statement_trends import FinancialStatementTrends


class TestFinancialStatementTrends(unittest.TestCase):
    def test_returns_latest_row_without_trend_adjustment_for_short_series(self) -> None:
        data = pd.DataFrame(
            {
                "end_date": pd.to_datetime(["2023-12-31", "2024-12-31"]),
                "assets": [100.0, 120.0],
                "revenue": [200.0, 220.0],
            }
        )

        adjusted = FinancialStatementTrends().adjust_financial_statements_by_trend(data)

        self.assertEqual(len(adjusted), 1)
        self.assertEqual(adjusted["assets"].iloc[0], 120.0)
        self.assertEqual(adjusted["revenue"].iloc[0], 220.0)

    def test_requires_end_date_column(self) -> None:
        with self.assertRaises(ValueError):
            FinancialStatementTrends().adjust_financial_statements_by_trend(
                pd.DataFrame({"assets": [100.0]})
            )

    def test_adjusts_longer_series_and_ignores_unknown_columns(self) -> None:
        data = pd.DataFrame(
            {
                "end_date": pd.to_datetime(
                    [
                        "2020-12-31",
                        "2021-12-31",
                        "2022-12-31",
                        "2023-12-31",
                        "2024-12-31",
                    ]
                ),
                "assets": [100.0, 110.0, 121.0, 133.1, 146.41],
                "revenue": [200.0, 220.0, 242.0, 266.2, 292.82],
                "unknown": [1, 2, 3, 4, 5],
            }
        )

        adjusted = FinancialStatementTrends().adjust_financial_statements_by_trend(data)

        self.assertEqual(len(adjusted), 1)
        self.assertNotEqual(adjusted["assets"].iloc[0], 146.41)
        self.assertNotEqual(adjusted["revenue"].iloc[0], 292.82)
        self.assertEqual(adjusted["unknown"].iloc[0], 5)

    def test_rejects_empty_dataframe(self) -> None:
        with self.assertRaises(ValueError):
            FinancialStatementTrends().adjust_financial_statements_by_trend(
                pd.DataFrame()
            )


if __name__ == "__main__":
    unittest.main()
