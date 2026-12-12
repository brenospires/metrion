"""Train and use peer-market Bayesian financial-statement forecasts.

The model estimates one-period transitions for canonical, unnormalized
financial-statement measures. It assumes that the configured peer companies
reasonably represent the market being studied. This population choice can
strongly bias the posterior: results are conditional on the selected peers and
must not be generalized to materially different populations.

Targeted peer populations can nevertheless be useful for prospect evaluation,
market analysis, and strategic forward-looking risk reviews when the selected
population closely matches the population under study.

Low, median, and high market scenarios use the 20th, 50th, and 80th
percentiles of observed next-period peer outcomes. Outputs are peer-market-
implied scenarios, not securities-price signals, analyst consensus, or
management guidance. Limitations include selection and survivorship bias,
missing SEC facts, taxonomy mappings, structural breaks, and historical-data
dependence.

Command-line usage:

    python models/financial_statements_probabilities.py train

    python models/financial_statements_probabilities.py forecast \
        --ticker AAPL \
        --sector TECHNOLOGY_SOFTWARE \
        --start-date 2021-01-01 \
        --end-date 2026-12-31
"""

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy.stats import t

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(PROJECT_ROOT))

from config.sec import MEASURE_CANDIDATES
from config.system_defaults import SEC_PROVIDER
from data_models.company_sector import COMPANY_SECTORS, DEFAULT_COMPANY_SECTOR
from data_models.financial_statement_measure import FinancialStatementMeasure
from data_models.financial_statement_probas import (
    FinancialStatementProbabilityForecast,
    FinancialStatementTransitionParameters,
)
from data_models.time_series_frequency import TimeSeriesFrequency
from tools.data_providers.sec import SECProvider
from utils.dataframe import with_end_date_column
from utils.numeric import to_float_or_none


DEFAULT_CACHE_DIRECTORY = PROJECT_ROOT / "data" / "financial_statements"
DEFAULT_ARTIFACT_PATH = (
    PROJECT_ROOT / "data" / "models" / "financial_statement_forecast.json"
)

DEFAULT_TRAINING_YEARS = 10
DEFAULT_ADVI_ITERATIONS = 10_000
DEFAULT_POSTERIOR_DRAWS = 1_000
DEFAULT_RANDOM_SEED = 42

LOW_QUANTILE = 0.20
MEDIAN_QUANTILE = 0.50
HIGH_QUANTILE = 0.80


class FinancialStatementsProbabilities:
    """Load trained transition parameters and forecast one annual period."""

    def __init__(self, artifact_path: str | Path = DEFAULT_ARTIFACT_PATH) -> None:
        self.artifact_path = Path(artifact_path)
        self.artifact = self._load_artifact()

    @property
    def available(self) -> bool:
        return bool(self.artifact.get("models"))

    @property
    def premise(self) -> str | None:
        value = self.artifact.get("premise")
        return str(value) if value else None

    @property
    def scenario_quantiles(self) -> dict[str, float]:
        return dict(self.artifact.get("scenario_quantiles") or {})

    def forecast_statement(
        self,
        current_statement: pd.DataFrame,
        sector: str,
    ) -> dict[str, dict[str, Any]]:
        """Forecast every available canonical raw measure independently."""

        if len(current_statement) != 1:
            raise ValueError("Forecasting requires one current statement row")

        forecasts: dict[str, dict[str, Any]] = {}
        row = current_statement.iloc[0]

        for measure in FinancialStatementMeasure:
            if measure.value not in current_statement.columns:
                continue

            value = to_float_or_none(row[measure.value])
            if value is None:
                continue

            parameters = self._parameters_for(sector, measure)
            if parameters is None:
                continue

            forecast = self._forecast_value(value, parameters)
            forecasts[measure.value] = forecast.model_dump(mode="json")

        return forecasts

    def build_proposed_statement(
        self,
        current_statement: pd.DataFrame,
        forecasts: dict[str, dict[str, Any]],
    ) -> pd.DataFrame:
        """Return a distinct t+1 statement populated by forecast medians."""

        if len(current_statement) != 1:
            raise ValueError("A proposed statement requires one current row")

        proposed = current_statement.copy()
        for measure, forecast in forecasts.items():
            proposed.loc[:, measure] = forecast["projected_median"]

        if "end_date" in proposed.columns:
            current_date = pd.Timestamp(proposed["end_date"].iloc[0])
            proposed.loc[:, "end_date"] = current_date + pd.DateOffset(years=1)

        return proposed

    def _load_artifact(self) -> dict[str, Any]:
        if not self.artifact_path.exists():
            return {}

        with self.artifact_path.open(encoding="utf-8") as artifact_file:
            artifact = json.load(artifact_file)

        if artifact.get("schema_version") != 1:
            raise ValueError("Unsupported financial forecast artifact schema")

        return artifact

    def _parameters_for(
        self,
        sector: str,
        measure: FinancialStatementMeasure,
    ) -> FinancialStatementTransitionParameters | None:
        models = self.artifact.get("models") or {}
        keys = (
            f"{sector}|{measure.value}",
            f"{DEFAULT_COMPANY_SECTOR}|{measure.value}",
            f"ALL_SECTORS|{measure.value}",
        )

        for key in keys:
            if key in models:
                return FinancialStatementTransitionParameters(**models[key])

        return None

    def _forecast_value(
        self,
        current_value: float,
        parameters: FinancialStatementTransitionParameters,
    ) -> FinancialStatementProbabilityForecast:
        current_transformed = self._signed_log(current_value)
        location = parameters.intercept + parameters.slope * current_transformed
        distribution = t(
            df=parameters.degrees_of_freedom,
            loc=location,
            scale=parameters.sigma,
        )

        probability_low = float(distribution.cdf(parameters.market_low))
        probability_high = float(1.0 - distribution.cdf(parameters.market_high))
        probability_typical = float(
            max(0.0, 1.0 - probability_low - probability_high)
        )
        probabilities = {
            "low": probability_low,
            "typical": probability_typical,
            "high": probability_high,
        }

        official_candidates = MEASURE_CANDIDATES[parameters.measure]
        official_metric = (
            f"SEC US-GAAP {official_candidates[0]}"
            if official_candidates
            else "Derived from canonical SEC US-GAAP facts"
        )

        return FinancialStatementProbabilityForecast(
            sector=parameters.sector,
            measure=parameters.measure,
            official_metric=official_metric,
            current_value=current_value,
            projected_median=self._inverse_signed_log(location),
            predictive_low=self._inverse_signed_log(
                float(distribution.ppf(LOW_QUANTILE))
            ),
            predictive_high=self._inverse_signed_log(
                float(distribution.ppf(HIGH_QUANTILE))
            ),
            market_low=self._inverse_signed_log(parameters.market_low),
            market_median=self._inverse_signed_log(parameters.market_median),
            market_high=self._inverse_signed_log(parameters.market_high),
            probability_low=probability_low,
            probability_typical=probability_typical,
            probability_high=probability_high,
            most_likely_scenario=max(probabilities, key=probabilities.get),
            sample_size=parameters.sample_size,
        )

    @staticmethod
    def _signed_log(value: float) -> float:
        return float(np.sign(value) * np.log1p(abs(value)))

    @staticmethod
    def _inverse_signed_log(value: float) -> float:
        return float(np.sign(value) * np.expm1(abs(value)))


def retrieve_peer_statements(
    training_start_date: date,
    training_end_date: date,
    cache_directory: Path = DEFAULT_CACHE_DIRECTORY,
) -> tuple[pd.DataFrame, list[dict[str, str]]]:
    """Retrieve configured SEC peers, reusing locally cached CSV observations."""

    cache_directory.mkdir(parents=True, exist_ok=True)
    sec_provider = SECProvider(provider=SEC_PROVIDER)
    statement_frames: list[pd.DataFrame] = []
    retrieval_errors: list[dict[str, str]] = []

    for sector in COMPANY_SECTORS:
        sector_name = sector["name"]
        if sector_name == DEFAULT_COMPANY_SECTOR:
            continue

        for ticker in sector["tickers"]:
            cache_path = cache_directory / f"{ticker}.csv"
            try:
                if cache_path.exists():
                    statements = pd.read_csv(
                        cache_path,
                        parse_dates=["end_date"],
                    )
                else:
                    statements = sec_provider.fetch_financial_statements(
                        ticker=ticker,
                        market="USA",
                        frequency=TimeSeriesFrequency.ANNUAL,
                        start_date=training_start_date,
                        end_date=training_end_date,
                    ).reset_index()
                    statements.to_csv(cache_path, index=False)

                if statements.empty:
                    continue

                statements["ticker"] = ticker
                statements["sector"] = sector_name
                statement_frames.append(statements)
            except Exception as exc:
                retrieval_errors.append(
                    {
                        "ticker": ticker,
                        "error": str(exc),
                    }
                )

    if not statement_frames:
        raise RuntimeError("No SEC peer statements were available for training")

    statements_df = pd.concat(statement_frames, ignore_index=True)
    statements_df["end_date"] = pd.to_datetime(statements_df["end_date"])

    return statements_df, retrieval_errors


def build_transition_data(statements: pd.DataFrame) -> pd.DataFrame:
    """Build consecutive signed-log transitions for every canonical measure."""

    transition_frames: list[pd.DataFrame] = []

    for measure in FinancialStatementMeasure:
        if measure.value not in statements.columns:
            continue

        columns = ["ticker", "sector", "end_date", measure.value]
        measure_frame = statements[columns].copy()
        measure_frame[measure.value] = measure_frame[measure.value].map(
            to_float_or_none
        )
        measure_frame = measure_frame.dropna(subset=[measure.value])
        measure_frame = measure_frame.sort_values(["ticker", "end_date"])
        measure_frame["next_value"] = measure_frame.groupby("ticker")[
            measure.value
        ].shift(-1)
        measure_frame = measure_frame.dropna(subset=["next_value"])
        if measure_frame.empty:
            continue

        measure_frame["measure"] = measure.value
        measure_frame["current_transformed"] = (
            np.sign(measure_frame[measure.value])
            * np.log1p(measure_frame[measure.value].abs())
        )
        measure_frame["next_transformed"] = (
            np.sign(measure_frame["next_value"])
            * np.log1p(measure_frame["next_value"].abs())
        )
        transition_frames.append(measure_frame)

    if not transition_frames:
        raise RuntimeError("No consecutive financial-statement transitions found")

    transitions = pd.concat(transition_frames, ignore_index=True)
    group_counts = (
        transitions.groupby(["sector", "measure"])
        .size()
        .rename("sample_size")
        .reset_index()
    )
    supported_groups = group_counts[group_counts["sample_size"] >= 2][
        ["sector", "measure"]
    ]
    transitions = transitions.merge(
        supported_groups,
        on=["sector", "measure"],
        how="inner",
    )
    transitions["group"] = (
        transitions["sector"] + "|" + transitions["measure"]
    )

    return transitions


def fit_transition_model(
    transitions: pd.DataFrame,
    advi_iterations: int = DEFAULT_ADVI_ITERATIONS,
    posterior_draws: int = DEFAULT_POSTERIOR_DRAWS,
    random_seed: int = DEFAULT_RANDOM_SEED,
) -> dict[str, Any]:
    """Fit the hierarchical Student-t signed-log change model with ADVI."""

    if advi_iterations <= 0:
        raise ValueError("advi_iterations must be positive")
    if posterior_draws <= 0:
        raise ValueError("posterior_draws must be positive")

    # PyMC is intentionally imported only for training. Runtime artifact usage
    # does not need to initialize the probabilistic-programming stack.
    import pymc as pm

    group_names = sorted(transitions["group"].unique())
    measure_names = sorted(transitions["measure"].unique())
    group_lookup = {
        name: position
        for position, name in enumerate(group_names)
    }
    measure_lookup = {
        name: position
        for position, name in enumerate(measure_names)
    }
    group_measure_idx = np.array(
        [
            measure_lookup[group_name.split("|", 1)[1]]
            for group_name in group_names
        ]
    )
    group_idx = transitions["group"].map(group_lookup).to_numpy()
    signed_log_changes = (
        transitions["next_transformed"]
        - transitions["current_transformed"]
    ).to_numpy(dtype=float)

    coordinates = {
        "observation": np.arange(len(transitions)),
        "group": group_names,
        "measure": measure_names,
    }

    with pm.Model(coords=coordinates):
        observation_group = pm.Data(
            "observation_group",
            group_idx,
            dims="observation",
        )
        measure_change = pm.Normal(
            "measure_change",
            mu=0.0,
            sigma=1.0,
            dims="measure",
        )
        change_scale = pm.HalfNormal(
            "change_scale",
            sigma=0.5,
            dims="measure",
        )
        group_change = pm.Normal(
            "group_change",
            mu=measure_change[group_measure_idx],
            sigma=change_scale[group_measure_idx],
            dims="group",
        )
        group_sigma = pm.HalfNormal(
            "group_sigma",
            sigma=1.0,
            dims="group",
        )
        degrees_of_freedom = (
            pm.Exponential("nu_minus_two", lam=0.1) + 2.0
        )

        pm.StudentT(
            "observed",
            nu=degrees_of_freedom,
            mu=group_change[observation_group],
            sigma=group_sigma[observation_group],
            observed=signed_log_changes,
            dims="observation",
        )
        approximation = pm.fit(
            n=advi_iterations,
            method="advi",
            callbacks=[
                pm.callbacks.CheckParametersConvergence(tolerance=1e-3)
            ],
            random_seed=random_seed,
        )
        trace = approximation.sample(
            draws=posterior_draws,
            random_seed=random_seed,
            return_inferencedata=True,
        )

    posterior = trace.posterior
    return {
        "group_names": group_names,
        "measure_names": measure_names,
        "group_intercepts": posterior["group_change"]
        .mean(("chain", "draw"))
        .to_numpy(),
        "group_sigmas": posterior["group_sigma"]
        .mean(("chain", "draw"))
        .to_numpy(),
        "measure_intercepts": posterior["measure_change"]
        .mean(("chain", "draw"))
        .to_numpy(),
        "degrees_of_freedom": (
            float(posterior["nu_minus_two"].mean()) + 2.0
        ),
        "final_variational_loss": float(approximation.hist[-1]),
    }


def build_artifact_models(
    transitions: pd.DataFrame,
    fitted_parameters: dict[str, Any],
) -> dict[str, dict[str, Any]]:
    """Convert posterior summaries and empirical scenario bands to JSON data."""

    group_names = fitted_parameters["group_names"]
    measure_names = fitted_parameters["measure_names"]
    group_intercepts = fitted_parameters["group_intercepts"]
    group_sigmas = fitted_parameters["group_sigmas"]
    measure_intercepts = fitted_parameters["measure_intercepts"]
    degrees_of_freedom = fitted_parameters["degrees_of_freedom"]
    artifact_models: dict[str, dict[str, Any]] = {}

    for group_position, group_name in enumerate(group_names):
        sector_name, measure_name = group_name.split("|", 1)
        group_data = transitions[transitions["group"] == group_name]
        market_quantiles = group_data["next_transformed"].quantile(
            [LOW_QUANTILE, MEDIAN_QUANTILE, HIGH_QUANTILE]
        )
        artifact_models[group_name] = {
            "sector": sector_name,
            "measure": measure_name,
            "intercept": float(group_intercepts[group_position]),
            "slope": 1.0,
            "sigma": max(float(group_sigmas[group_position]), 1e-6),
            "degrees_of_freedom": degrees_of_freedom,
            "market_low": float(market_quantiles.loc[LOW_QUANTILE]),
            "market_median": float(market_quantiles.loc[MEDIAN_QUANTILE]),
            "market_high": float(market_quantiles.loc[HIGH_QUANTILE]),
            "sample_size": int(len(group_data)),
        }

    for measure_position, measure_name in enumerate(measure_names):
        measure_data = transitions[transitions["measure"] == measure_name]
        measure_group_positions = [
            position
            for position, group_name in enumerate(group_names)
            if group_name.endswith(f"|{measure_name}")
        ]
        market_quantiles = measure_data["next_transformed"].quantile(
            [LOW_QUANTILE, MEDIAN_QUANTILE, HIGH_QUANTILE]
        )
        artifact_models[f"ALL_SECTORS|{measure_name}"] = {
            "sector": "ALL_SECTORS",
            "measure": measure_name,
            "intercept": float(measure_intercepts[measure_position]),
            "slope": 1.0,
            "sigma": max(
                float(np.median(group_sigmas[measure_group_positions])),
                1e-6,
            ),
            "degrees_of_freedom": degrees_of_freedom,
            "market_low": float(market_quantiles.loc[LOW_QUANTILE]),
            "market_median": float(market_quantiles.loc[MEDIAN_QUANTILE]),
            "market_high": float(market_quantiles.loc[HIGH_QUANTILE]),
            "sample_size": int(len(measure_data)),
        }

    return artifact_models


def train_financial_statement_model(
    years: int = DEFAULT_TRAINING_YEARS,
    artifact_path: str | Path = DEFAULT_ARTIFACT_PATH,
    cache_directory: str | Path = DEFAULT_CACHE_DIRECTORY,
    advi_iterations: int = DEFAULT_ADVI_ITERATIONS,
    posterior_draws: int = DEFAULT_POSTERIOR_DRAWS,
    random_seed: int = DEFAULT_RANDOM_SEED,
    training_end_date: date | None = None,
) -> dict[str, Any]:
    """Retrieve peers, train the Bayesian model, and save the artifact."""

    if years <= 0:
        raise ValueError("years must be positive")

    resolved_end_date = training_end_date or date.today()
    training_start_date = resolved_end_date - timedelta(days=365 * years)
    statements, retrieval_errors = retrieve_peer_statements(
        training_start_date=training_start_date,
        training_end_date=resolved_end_date,
        cache_directory=Path(cache_directory),
    )
    print(
        f"Loaded {len(statements):,} annual statements for "
        f"{statements['ticker'].nunique():,} peer companies; "
        f"{len(retrieval_errors):,} retrieval errors."
    )

    transitions = build_transition_data(statements)
    group_count = transitions["group"].nunique()
    measure_count = transitions["measure"].nunique()
    print(
        f"Training with {len(transitions):,} transitions across "
        f"{group_count:,} sector-measure groups and "
        f"{measure_count:,} measures."
    )

    fitted_parameters = fit_transition_model(
        transitions=transitions,
        advi_iterations=advi_iterations,
        posterior_draws=posterior_draws,
        random_seed=random_seed,
    )
    artifact_models = build_artifact_models(
        transitions=transitions,
        fitted_parameters=fitted_parameters,
    )
    artifact = {
        "schema_version": 1,
        "trained_at": date.today().isoformat(),
        "provider": "SEC",
        "frequency": "annual",
        "premise": (
            "Configured peer companies are treated as a reasonable "
            "representation of the market. Population selection can strongly "
            "bias the posterior; outputs are peer-market-implied scenarios "
            "rather than traded-market expectations."
        ),
        "scenario_quantiles": {
            "low": LOW_QUANTILE,
            "median": MEDIAN_QUANTILE,
            "high": HIGH_QUANTILE,
        },
        "training": {
            "start_date": training_start_date.isoformat(),
            "end_date": resolved_end_date.isoformat(),
            "companies": int(statements["ticker"].nunique()),
            "transitions": int(len(transitions)),
            "retrieval_errors": retrieval_errors,
            "advi_iterations": advi_iterations,
            "posterior_draws": posterior_draws,
            "random_seed": random_seed,
            "final_variational_loss": fitted_parameters[
                "final_variational_loss"
            ],
        },
        "models": artifact_models,
    }

    resolved_artifact_path = Path(artifact_path)
    resolved_artifact_path.parent.mkdir(parents=True, exist_ok=True)
    with resolved_artifact_path.open("w", encoding="utf-8") as artifact_file:
        json.dump(artifact, artifact_file, indent=2)

    print(
        f"Saved {len(artifact_models):,} forecast parameter sets to "
        f"{resolved_artifact_path}"
    )
    return artifact


def forecast_ticker(
    ticker: str,
    sector: str,
    start_date: date,
    end_date: date,
    artifact_path: str | Path = DEFAULT_ARTIFACT_PATH,
) -> dict[str, Any]:
    """Retrieve the latest statement and use the trained artifact once."""

    statements = SECProvider(provider=SEC_PROVIDER).fetch_financial_statements(
        ticker=ticker,
        market="USA",
        frequency=TimeSeriesFrequency.ANNUAL,
        start_date=start_date,
        end_date=end_date,
    )
    if statements.empty:
        raise ValueError(f"No financial statements found for ticker {ticker}")

    statements = with_end_date_column(statements).sort_values("end_date")
    current_statement = statements.iloc[[-1]]
    probability_model = FinancialStatementsProbabilities(artifact_path)
    if not probability_model.available:
        raise FileNotFoundError(
            f"No trained financial forecast artifact at {artifact_path}"
        )

    forecasts = probability_model.forecast_statement(
        current_statement=current_statement,
        sector=sector,
    )
    proposed_statement = probability_model.build_proposed_statement(
        current_statement=current_statement,
        forecasts=forecasts,
    )
    return {
        "ticker": ticker,
        "sector": sector,
        "premise": probability_model.premise,
        "scenario_quantiles": probability_model.scenario_quantiles,
        "current_period": str(current_statement["end_date"].iloc[0]),
        "forecast_period": str(proposed_statement["end_date"].iloc[0]),
        "measure_forecasts": forecasts,
    }


def _build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Train or use financial-statement Bayesian forecasts."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    train_parser = subparsers.add_parser(
        "train",
        help="Train and save the peer-market model artifact.",
    )
    train_parser.add_argument("--years", type=int, default=DEFAULT_TRAINING_YEARS)
    train_parser.add_argument(
        "--iterations",
        type=int,
        default=DEFAULT_ADVI_ITERATIONS,
    )
    train_parser.add_argument(
        "--draws",
        type=int,
        default=DEFAULT_POSTERIOR_DRAWS,
    )
    train_parser.add_argument(
        "--artifact",
        type=Path,
        default=DEFAULT_ARTIFACT_PATH,
    )

    forecast_parser = subparsers.add_parser(
        "forecast",
        help="Forecast one ticker with an existing trained artifact.",
    )
    forecast_parser.add_argument("--ticker", required=True)
    forecast_parser.add_argument("--sector", required=True)
    forecast_parser.add_argument(
        "--start-date",
        type=date.fromisoformat,
        required=True,
    )
    forecast_parser.add_argument(
        "--end-date",
        type=date.fromisoformat,
        required=True,
    )
    forecast_parser.add_argument(
        "--artifact",
        type=Path,
        default=DEFAULT_ARTIFACT_PATH,
    )

    return parser


def main() -> None:
    """Run training or a single trained-model forecast from the terminal."""

    arguments = _build_argument_parser().parse_args()
    if arguments.command == "train":
        train_financial_statement_model(
            years=arguments.years,
            artifact_path=arguments.artifact,
            advi_iterations=arguments.iterations,
            posterior_draws=arguments.draws,
        )
        return

    result = forecast_ticker(
        ticker=arguments.ticker,
        sector=arguments.sector,
        start_date=arguments.start_date,
        end_date=arguments.end_date,
        artifact_path=arguments.artifact,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
