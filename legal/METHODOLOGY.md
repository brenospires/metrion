# Trend Adjustment

Historical financial ratios are calculated deterministically from canonical
financial-statement measures. Historical baselines reduce the influence of a
single reporting-period anomaly before the current risk score is calculated.

# Peer-Market Bayesian Forecast

The one-period financial forecast treats the configured peer companies as a
reasonable representation of the relevant market. This is a modeling premise,
not a claim that the peer sample is exhaustive or investable.

Each canonical, unnormalized financial-statement measure is modeled
independently in signed-log space. Signed logs preserve negative income and
cash-flow observations while reducing scale differences. A hierarchical
Student-t transition model estimates the next annual observation conditional
on the current observation, financial measure, and economic sector. The
Student-t likelihood reduces sensitivity to unusually large company or filing
observations.

The low, median, and high market reference values are the 20th, 50th, and 80th
percentiles of observed peer-company next-period outcomes. For a company under
analysis, the model calculates the posterior predictive probability of a next
value below the low reference, inside the typical range, or above the high
reference. These outputs are peer-market-implied scenarios. They are not
derived from securities prices, analyst consensus, management guidance, or
macroeconomic forecasts.

The posterior median of every available raw measure forms a distinct proposed
statement at `t+1`. Financial ratios are then recalculated deterministically
from the current `t` statement and that one-step-ahead proposition. The final
row produces a prospective risk score using the same score functions and
sector configuration as the current analysis. Provider-observed values remain
separate from all proposed values.

The forecast is subject to peer-selection bias, survivorship bias, missing SEC
facts, taxonomy mapping limitations, structural breaks, and the assumption
that historical peer transitions remain informative. Sector-relative raw
amounts also reflect company scale. Forecast probabilities should therefore be
read as scenario evidence rather than investment advice or precise point
predictions.
