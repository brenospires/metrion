from time import perf_counter
from datetime import date, datetime, timedelta

import pandas as pd

from config.system_defaults import (
    FRED_PROVIDER,
    SEC_PROVIDER,
    MACROECONOMIC_HISTORY_YEARS,
)
from config.trend_analysis import (
    MACROECONOMIC_BASELINE_WINDOW,
    FINANCIAL_STATEMENT_BASELINE_WINDOW,
)
from data_models.company_sector import DEFAULT_COMPANY_SECTOR
from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.time_series_frequency import TimeSeriesFrequency
from models.financial_statements_probabilities import FinancialStatementsProbabilities
from workflow.state import AgentState
from tools.company_metrics import CompanyMetrics
from tools.company_risk_score import calculate_company_risk_score
from tools.data_providers.fred import FredProvider
from tools.data_providers.sec import SECProvider
from tools.macroeconomic_risk_score import calculate_macroeconomic_risk_score
from tools.time_series_trends import TimeSeriesTrends
from utils.dataframe import with_end_date_column
from utils.time_series import drop_incomplete_periods


class ResearcherAgent:
    def __init__(self, state: AgentState):
        self.state = state

    def retrieve_data(self) -> AgentState:
        """Retrieve data based on the current state."""

        if self.state["status"] != "ready_for_pipeline":
            raise ValueError("Cannot retrieve data when the state is not ready for pipeline.")

        self._retrieve_company_financial_context()
        return self.state

    def _retrieve_company_financial_context(self) -> None:
        """Retrieve statements, observed metrics, and risk scores per company.

        Observed metrics come from the latest reported period and are given to
        the model as ground truth. Risk scores use historical baselines so that
        one-off anomalies do not dominate the score.
        """

        company_data = {}
        company_metrics = {}
        company_scoring_metrics = {}
        company_risk_scores = {}
        company_financial_forecasts = {}
        company_prospective_metrics = {}
        company_prospective_risk_scores = {}

        economic_sectors = self.state.get("economic_sector") or []
        probability_model = FinancialStatementsProbabilities()
        # One provider per analysis, so the SEC ticker mapping downloads once.
        sec_tool = SECProvider(provider=SEC_PROVIDER)

        for position, ticker in enumerate(self.state["tickers"]):
            started_at = perf_counter()
            financial_statements = sec_tool.fetch_financial_statements(
                ticker=ticker,
                market="USA",
                frequency=TimeSeriesFrequency.ANNUAL,
                start_date=self._parse_date(self.state["start_date"]),
                end_date=self._parse_date(self.state["end_date"]),
            )
            self._log_duration(f"{ticker} SEC fetch", started_at)

            if len(financial_statements) == 0:
                self.state["status"] = "done"
                self.state["answer"] = "Failed to retrieve data."
                return

            financial_statements = with_end_date_column(financial_statements)
            financial_statements = financial_statements.sort_values("end_date")
            latest_financial_statement = financial_statements.iloc[[-1]]

            started_at = perf_counter()
            metrics_tool = CompanyMetrics()
            observed_metrics = metrics_tool.calculate_metrics(
                latest_financial_statement
            )
            metric_series = metrics_tool.calculate_metric_series(
                financial_statements
            )
            self._log_duration(f"{ticker} metrics", started_at)

            started_at = perf_counter()
            scoring_metrics = TimeSeriesTrends().calculate_historical_baseline(
                df=metric_series,
                columns=CompanyMetrics.METRIC_COLUMNS,
                window=FINANCIAL_STATEMENT_BASELINE_WINDOW,
            )
            self._log_duration(f"{ticker} historical baseline", started_at)

            sector = (
                economic_sectors[position]
                if position < len(economic_sectors)
                else DEFAULT_COMPANY_SECTOR
            )

            started_at = perf_counter()
            score = calculate_company_risk_score(scoring_metrics, sector)
            self._log_duration(f"{ticker} risk score", started_at)

            if probability_model.available:
                started_at = perf_counter()
                forecasts = probability_model.forecast_statement(
                    current_statement=latest_financial_statement,
                    sector=sector,
                )
                if forecasts:
                    proposed_statement = probability_model.build_proposed_statement(
                        current_statement=latest_financial_statement,
                        forecasts=forecasts,
                    )
                    current_and_proposed = pd.concat(
                        [latest_financial_statement, proposed_statement],
                        ignore_index=True,
                    )
                    prospective_series = metrics_tool.calculate_metric_series(
                        current_and_proposed
                    )
                    prospective_metrics = {
                        metric: prospective_series.iloc[-1][metric]
                        for metric in CompanyMetrics.METRIC_COLUMNS
                    }
                    prospective_score = calculate_company_risk_score(
                        prospective_metrics,
                        sector,
                    )
                    company_financial_forecasts[ticker] = {
                        "premise": probability_model.premise,
                        "scenario_quantiles": probability_model.scenario_quantiles,
                        "current_period": str(
                            latest_financial_statement["end_date"].iloc[0]
                        ),
                        "forecast_period": str(proposed_statement["end_date"].iloc[0]),
                        "measure_forecasts": forecasts,
                    }
                    company_prospective_metrics[ticker] = prospective_metrics
                    company_prospective_risk_scores[ticker] = prospective_score
                self._log_duration(f"{ticker} Bayesian forecast", started_at)

            company_data[ticker] = latest_financial_statement.to_dict()
            company_metrics[ticker] = observed_metrics
            company_scoring_metrics[ticker] = scoring_metrics
            company_risk_scores[ticker] = score

        self.state["status"] = "ready_for_response"
        self.state["company_data"] = company_data
        self.state["company_metrics"] = company_metrics
        self.state["company_scoring_metrics"] = company_scoring_metrics
        self.state["company_risk_scores"] = company_risk_scores
        self.state["company_financial_forecasts"] = company_financial_forecasts
        self.state["company_prospective_metrics"] = company_prospective_metrics
        self.state["company_prospective_risk_scores"] = (
            company_prospective_risk_scores
        )

        macro_data, macro_scoring_data = self._retrieve_macroeconomic_data()
        self.state["macro_data"] = macro_data
        self.state["macro_scoring_data"] = macro_scoring_data
        self.state["macro_risk_score"] = calculate_macroeconomic_risk_score(
            macro_scoring_data
        )

    def _retrieve_macroeconomic_data(
        self,
    ) -> tuple[dict[str, float | None], dict[str, float | None]]:
        """Return observed latest macro values and their historical baselines."""

        analysis_end_date = self._parse_date(self.state["end_date"])
        macro_start_date = (
            pd.Timestamp(analysis_end_date)
            - pd.DateOffset(years=MACROECONOMIC_HISTORY_YEARS)
        ).date()

        started_at = perf_counter()
        fred_tool = FredProvider(provider=FRED_PROVIDER)
        macroeconomic_metrics = fred_tool.fetch_macroeconomic_metrics(
            country="USA",
            frequency=TimeSeriesFrequency.MONTHLY,
            start_date=macro_start_date,
            end_date=analysis_end_date,
        )
        self._log_duration("FRED fetch", started_at)

        # A period still in progress (today's month, for example) is dropped
        # so the latest value always describes a complete period.
        last_complete_day = min(analysis_end_date, date.today() - timedelta(days=1))
        macroeconomic_metrics = drop_incomplete_periods(
            with_end_date_column(macroeconomic_metrics),
            last_complete_day,
        )

        started_at = perf_counter()
        observed_values = self._latest_metric_values(macroeconomic_metrics)
        scoring_values = self._macro_baseline_values(macroeconomic_metrics)
        self._log_duration("macro historical baseline", started_at)

        return observed_values, scoring_values

    @staticmethod
    def _macro_baseline_values(data: pd.DataFrame) -> dict[str, float | None]:
        """Compute baselines per series, since each series has its own release dates."""

        trends = TimeSeriesTrends()
        baselines: dict[str, float | None] = {}

        for measure in MacroeconomicMesures:
            if measure.value not in data.columns:
                continue

            series = data[["end_date", measure.value]].dropna()
            if series.empty:
                baselines[measure.value] = None
                continue

            baselines.update(
                trends.calculate_historical_baseline(
                    df=series,
                    columns=[measure.value],
                    window=MACROECONOMIC_BASELINE_WINDOW,
                )
            )

        return baselines

    @staticmethod
    def _log_duration(step: str, started_at: float) -> None:
        print(f"[RESEARCHER TIMING] {step}: {perf_counter() - started_at:.2f}s")

    @staticmethod
    def _latest_metric_values(data: pd.DataFrame) -> dict[str, float | None]:
        latest_values: dict[str, float | None] = {}

        for column in data.columns:
            try:
                metric_name = MacroeconomicMesures(str(column)).value
            except ValueError:
                continue

            series = data[column].dropna()
            latest_values[metric_name] = (
                float(series.iloc[-1])
                if not series.empty
                else None
            )

        return latest_values

    def _set_missing_ticker_data_answer(self, ticker: str) -> None:
        self.state["company_data"] = {}
        self.state["company_metrics"] = {}
        self.state["answer"] = f"Data for ticker {ticker} not found."
        self.state["status"] = "done"

    @staticmethod
    def _parse_date(value: str | None) -> date:
        if value is None:
            raise ValueError("Date value is required for company data retrieval.")

        return datetime.strptime(value, "%Y-%m-%d").date()
