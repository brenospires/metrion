"""Configuration values for time-series trend adjustments."""

from enum import Enum

from config.settings import INVESTMENT_PROFILE


class InvestmentProfile(Enum):
    """User risk appetite for trend adjustments."""

    CONSERVATIVE = "CONSERVATIVE"
    MODERATE = "MODERATE"
    AGGRESSIVE = "AGGRESSIVE"


def parse_investment_profile(profile: str) -> InvestmentProfile:
    """Validate and return an investment-profile configuration value."""

    try:
        return InvestmentProfile(profile.upper())
    except ValueError as error:
        raise ValueError(
            f"Invalid INVESTMENT_PROFILE: {profile}. "
            "Must be CONSERVATIVE, MODERATE, or AGGRESSIVE."
        ) from error


# Three or fewer observations leave the latest row unchanged.
NO_TREND_ADJUSTMENT_MAX_PERIODS = 3

# Trend sensitivity multipliers by investment profile.
# Determines the maximum adjustment relative to the metric scale.
# adjusted = current + scale * normalized_trend * sensitivity
TREND_SENSITIVITY = {
    InvestmentProfile.CONSERVATIVE: 0.10,  # ±10% adjustment
    InvestmentProfile.MODERATE: 0.15,      # ±15% adjustment
    InvestmentProfile.AGGRESSIVE: 0.20,    # ±20% adjustment
}

TREND_ADJUSTMENT_LIMIT = TREND_SENSITIVITY[
    parse_investment_profile(INVESTMENT_PROFILE)
]
MIN_TREND_ADJUSTMENT = -TREND_ADJUSTMENT_LIMIT
MAX_TREND_ADJUSTMENT = TREND_ADJUSTMENT_LIMIT
