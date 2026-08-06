from pydantic import BaseModel, Field
from data_models.company_sectors import CompanySector
from data_models.financial_statement_measure import FinancialStatementMeasure

class FinancialStatementDistributionParameters(BaseModel):
    sector: CompanySector
    measure: FinancialStatementMeasure
    mean_log_value: float
    std_log_value: float
    sample_size: int = Field(ge=1)


class FinancialStatementProbabilityScore(BaseModel):
    sector: CompanySector
    measure: FinancialStatementMeasure
    value: float
    percentile: float = Field(ge=0.0, le=1.0)
    tail_probability_above: float = Field(ge=0.0, le=1.0)
    interpretation: str