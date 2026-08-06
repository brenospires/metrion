from datetime import date, datetime

import pandas as pd

from config.system_defaults import FRED_PROVIDER, SEC_PROVIDER
from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.time_series_frequency import TimeSeriesFrequency
from workflow.state import AgentState
from tools.company_metrics import CompanyMetrics
from tools.company_risk_score import calculate_company_risk_score
from tools.data_providers.fred import FredProvider
from tools.data_providers.sec import SECProvider
from tools.macroeconomic_risk_score import calculate_macroeconomic_risk_score
from tools.time_series_trends import TimeSeriesTrends
from utils.dataframe import with_end_date_column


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
        """Retrieve financial statements and calculate adjusted snapshot metrics."""

        company_data = {}
        company_metrics = {}
        company_risk_scores = {}

        i = 0
        economic_sector = self.state.get("economic_sector", None)
            
        for ticker in self.state["tickers"]:
            sec_tool = SECProvider(provider=SEC_PROVIDER)
            financial_statements = sec_tool.fetch_financial_statements(
                ticker=ticker,
                market="USA",
                frequency=TimeSeriesFrequency.ANNUAL,
                start_date=self._parse_date(self.state["start_date"]),
                end_date=self._parse_date(self.state["end_date"]),
            )

            if len(financial_statements) == 0:
                self.state["status"] = "done"
                self.state["answer"] = "Faild to retrive data."
                return 

            # if financial_statements is None or len(financial_statements) < 1:
            #     self._set_missing_ticker_data_answer(ticker)
            #     return

            financial_statements = with_end_date_column(financial_statements)
            financial_statements = financial_statements.sort_values("end_date")

            latest_financial_statement = financial_statements.iloc[[-1]]

            adjustment_tool = TimeSeriesTrends()
            adjusted_statements = adjustment_tool.adjust_financial_statements_by_trend(
                financial_statements
            )

            metrics_tool = CompanyMetrics()
            metrics = metrics_tool.calculate_metrics(adjusted_statements)

            score = calculate_company_risk_score(metrics, economic_sector[i])

            company_data[ticker] = latest_financial_statement.to_dict()
            company_risk_scores[ticker] = score
            company_metrics[ticker] = metrics
            i += 1

        self.state["status"] = "ready_for_response"
        self.state["company_data"] = company_data
        self.state["company_metrics"] = company_metrics
        self.state["company_risk_scores"] = company_risk_scores
        macro_data = self._retrieve_macroeconomic_data()
        macro_risk_score = calculate_macroeconomic_risk_score(macro_data)
        self.state["macro_data"] = macro_data
        self.state["macro_risk_score"] = macro_risk_score
        self.state["macro_summary"] = macro_risk_score

    def _retrieve_macroeconomic_data(self) -> dict[str, float | None]:
        fred_tool = FredProvider(provider=FRED_PROVIDER)
        macroeconomic_metrics = fred_tool.fetch_macroeconomic_metrics(
            country="USA",
            frequency=TimeSeriesFrequency.MONTHLY,
            start_date=self._parse_date(self.state["start_date"]),
            end_date=self._parse_date(self.state["end_date"]),
        )
        macroeconomic_metrics = with_end_date_column(macroeconomic_metrics)

        adjustment_tool = TimeSeriesTrends()
        adjusted_metrics = adjustment_tool.adjust_macroeconomic_metrics_by_trend(
            macroeconomic_metrics
        )

        return self._latest_metric_values(adjusted_metrics)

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
