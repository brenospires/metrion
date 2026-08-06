from enum import Enum


class MacroeconomicMesures(str, Enum):
    GDP_GROWTH = "gdp_growth"
    CPI_INFLATION = "cpi_inflation"
    UNEMPLOYMENT_RATE = "unemployment_rate"
    POLICY_RATE = "policy_rate"
    GOV_10Y_YIELD = "gov_10y_yield"
    YIELD_CURVE_10Y_2Y = "yield_curve_10y_2y"
    EXCHANGE_RATE_USD = "exchange_rate_usd"
    PMI = "pmi"
    INDUSTRIAL_PRODUCTION = "industrial_production"
    GOVERNMENT_DEBT_TO_GDP = "government_debt_to_gdp"
