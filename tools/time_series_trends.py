"""Domain-aware time-series trend adjustments."""

import pandas as pd

from config.trend_analysis import (
    MAX_TREND_ADJUSTMENT,
    MIN_TREND_ADJUSTMENT,
    NO_TREND_ADJUSTMENT_MAX_PERIODS,
)
from data_models.financial_statement_measure import (
    FINANCIAL_STATEMENT_MEASURE_INFO,
    FinancialStatementMeasure,
    FinancialStatementMeasureType,
)
from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.macroeconomic_risk_metric import MACROECONOMIC_RISK_CONFIGS


class TimeSeriesTrends:
    def adjust_financial_statements_by_trend(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        direction_by_column = {}

        for column in df.columns:
            try:
                measure = FinancialStatementMeasure(column)
            except ValueError:
                continue

            measure_type = FINANCIAL_STATEMENT_MEASURE_INFO[measure]["measure_type"]
            direction_by_column[column] = (
                -1.0
                if measure_type is FinancialStatementMeasureType.FLOW
                else 1.0
            )

        return self._adjust_by_trend(
            df=df,
            direction_by_column=direction_by_column,
            data_label="Financial statements",
        )

    def adjust_macroeconomic_metrics_by_trend(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:
        direction_by_column = {}

        for column in df.columns:
            try:
                measure = MacroeconomicMesures(column)
            except ValueError:
                continue

            config = MACROECONOMIC_RISK_CONFIGS.get(measure)
            if config is None:
                continue

            direction_by_column[column] = (
                1.0
                if config.direction == "higher_is_riskier"
                else -1.0
            )

        return self._adjust_by_trend(
            df=df,
            direction_by_column=direction_by_column,
            data_label="Macroeconomic metrics",
        )

    def _adjust_by_trend(
        self,
        df: pd.DataFrame,
        direction_by_column: dict[str, float],
        data_label: str,
    ) -> pd.DataFrame:
        if df.empty:
            raise ValueError(f"{data_label} DataFrame is empty")
        if "end_date" not in df.columns:
            raise ValueError(f"{data_label} require an end_date column")

        df = df.sort_values(by=["end_date"])
        df_trend = df.iloc[:-1].copy()
        df_current = df.iloc[[-1]].copy()

        if len(df) <= NO_TREND_ADJUSTMENT_MAX_PERIODS:
            return df_current

        df_trends = df_trend.ffill()

        for column, direction in direction_by_column.items():
            if column not in df_trend.columns:
                continue

            trend = df_trends[column].pct_change(fill_method=None).dropna()
            if trend.empty:
                continue

            trend_signal = trend.ewm(alpha=0.35).mean().iloc[-1]
            score = (trend < trend_signal).mean()
            adjustment = MIN_TREND_ADJUSTMENT + score * (
                MAX_TREND_ADJUSTMENT - MIN_TREND_ADJUSTMENT
            )
            df_current[column] *= 1 + adjustment * direction

        return df_current
