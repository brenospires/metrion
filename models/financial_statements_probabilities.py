from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from data_models.data_provider import DataProvider
from data_models.time_series_frequency import TimeSeriesFrequency
from data_models.financial_statement import FinancialStatementMeasure
from data_models.financial_statement_probas import FinancialStatementDistributionParameters
from tools.data_providers.sec import SECProvider

from data_models.company_sector import (
    CompanySector,
    COMPANY_SECTORS_BY_NAME,
    DEFAULT_COMPANY_SECTOR,
)

class FinancialStatementsProbabilities:
    def __init__(
        self,
        provider: DataProvider,
        company_sector: str = None,
        years: int = 10,
        market: str = "USA",
        frequency: TimeSeriesFrequency = TimeSeriesFrequency.ANNUAL,
    ) -> None:
        if years <= 0:
            raise ValueError("years must be positive")

        company_sector = company_sector or DEFAULT_COMPANY_SECTOR

        if company_sector not in COMPANY_SECTORS_BY_NAME:
            raise ValueError(f"Unsupported company sector: {company_sector}")

        self.provider = provider
        self.sec_provider = SECProvider(provider=provider)
        self.company_sector = company_sector
        self.sector: CompanySector = COMPANY_SECTORS_BY_NAME[company_sector]
        self.years = years
        self.market = market
        self.frequency = frequency

        self.peer_data: pd.DataFrame | None = None
        self.distribution_parameters: dict[
            tuple[str, FinancialStatementMeasure],
            FinancialStatementDistributionParameters,
        ] = {}