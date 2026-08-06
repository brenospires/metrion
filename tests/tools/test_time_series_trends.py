import unittest

import pandas as pd

from tools.time_series_trends import TimeSeriesTrends


class TestTimeSeriesTrends(unittest.TestCase):
    def test_adjusts_financial_statement_metrics_and_ignores_unknown_columns(self) -> None:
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

        adjusted = TimeSeriesTrends().adjust_financial_statements_by_trend(data)

        self.assertEqual(len(adjusted), 1)
        self.assertNotEqual(adjusted["assets"].iloc[0], 146.41)
        self.assertNotEqual(adjusted["revenue"].iloc[0], 292.82)
        self.assertEqual(adjusted["unknown"].iloc[0], 5)

    def test_adjusts_macroeconomic_metrics_using_risk_direction(self) -> None:
        data = pd.DataFrame(
            {
                "end_date": pd.to_datetime(
                    [
                        "2020-01-01",
                        "2021-01-01",
                        "2022-01-01",
                        "2023-01-01",
                        "2024-01-01",
                    ]
                ),
                "cpi_inflation": [2.0, 3.0, 4.0, 5.0, 6.0],
                "gdp_growth": [1.0, 1.5, 2.0, 2.5, 3.0],
                "unknown": [1, 2, 3, 4, 5],
            }
        )

        adjusted = TimeSeriesTrends().adjust_macroeconomic_metrics_by_trend(data)

        self.assertEqual(len(adjusted), 1)
        self.assertNotEqual(adjusted["cpi_inflation"].iloc[0], 6.0)
        self.assertNotEqual(adjusted["gdp_growth"].iloc[0], 3.0)
        self.assertEqual(adjusted["unknown"].iloc[0], 5)

    def test_returns_latest_row_without_trend_adjustment_for_short_series(self) -> None:
        data = pd.DataFrame(
            {
                "end_date": pd.to_datetime(["2023-01-01", "2024-01-01"]),
                "cpi_inflation": [3.0, 4.0],
            }
        )

        adjusted = TimeSeriesTrends().adjust_macroeconomic_metrics_by_trend(data)

        self.assertEqual(len(adjusted), 1)
        self.assertEqual(adjusted["cpi_inflation"].iloc[0], 4.0)

    def test_requires_end_date_column(self) -> None:
        with self.assertRaises(ValueError):
            TimeSeriesTrends().adjust_macroeconomic_metrics_by_trend(
                pd.DataFrame({"cpi_inflation": [3.0]})
            )

    def test_rejects_empty_dataframe(self) -> None:
        with self.assertRaises(ValueError):
            TimeSeriesTrends().adjust_macroeconomic_metrics_by_trend(
                pd.DataFrame()
            )


if __name__ == "__main__":
    unittest.main()
