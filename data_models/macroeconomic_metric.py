from datetime import date

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.time_series_frequency import TimeSeriesFrequency


class MacroeconomicMetric(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    id: int | None = Field(default=None, gt=0)
    provider_id: int = Field(gt=0)
    country: str = Field(min_length=1)
    measure: MacroeconomicMesures
    value: float
    unit: str = Field(min_length=1)
    frequency: TimeSeriesFrequency
    start_date: date | None = None
    end_date: date

    @field_validator("country")
    @classmethod
    def uppercase_country(cls, value: str) -> str:
        return value.upper()

    @model_validator(mode="after")
    def validate_dates(self) -> "MacroeconomicMetric":
        if self.start_date is not None and self.start_date > self.end_date:
            raise ValueError("start_date cannot be after end_date")

        return self
