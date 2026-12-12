from pydantic import BaseModel, Field

from data_models.financial_statement_measure import FinancialStatementMeasure


class FinancialStatementTransitionParameters(BaseModel):
    sector: str
    measure: FinancialStatementMeasure
    intercept: float
    slope: float
    sigma: float = Field(gt=0.0)
    degrees_of_freedom: float = Field(gt=2.0)
    market_low: float
    market_median: float
    market_high: float
    sample_size: int = Field(ge=2)


class FinancialStatementProbabilityForecast(BaseModel):
    sector: str
    measure: FinancialStatementMeasure
    official_metric: str
    current_value: float
    projected_median: float
    predictive_low: float
    predictive_high: float
    market_low: float
    market_median: float
    market_high: float
    probability_low: float = Field(ge=0.0, le=1.0)
    probability_typical: float = Field(ge=0.0, le=1.0)
    probability_high: float = Field(ge=0.0, le=1.0)
    most_likely_scenario: str
    sample_size: int = Field(ge=2)
