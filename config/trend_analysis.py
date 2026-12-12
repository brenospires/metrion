"""Configuration values for the historical baselines used in risk scoring."""

# Number of periods before the latest one used to estimate the historical
# baseline with a Theil-Sen line read at t-1.
# Annual financial statements: 5 years, so one isolated spike stays below the
# estimator's ~29% breakdown point.
FINANCIAL_STATEMENT_BASELINE_WINDOW = 5
# Monthly macroeconomic series: 6 months.
MACROECONOMIC_BASELINE_WINDOW = 6
