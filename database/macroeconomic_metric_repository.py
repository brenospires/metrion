from datetime import date

from data_models.macroeconomic_mesures import MacroeconomicMesures
from data_models.macroeconomic_metric import MacroeconomicMetric
from data_models.time_series_frequency import TimeSeriesFrequency
from database.base_repository import BaseRepository


class MacroeconomicMetricRepository(BaseRepository):
    def create_table(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS macroeconomic_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    provider_id INTEGER NOT NULL,
                    country TEXT NOT NULL,
                    measure TEXT NOT NULL,
                    value REAL NOT NULL,
                    unit TEXT NOT NULL,
                    frequency TEXT NOT NULL,
                    start_date TEXT,
                    end_date TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (provider_id) REFERENCES data_providers(id)
                )
                """
            )
            connection.execute(
                """
                CREATE UNIQUE INDEX IF NOT EXISTS uq_macroeconomic_metrics_identity
                ON macroeconomic_metrics (
                    provider_id,
                    UPPER(country),
                    measure,
                    frequency,
                    COALESCE(start_date, ''),
                    end_date,
                    unit
                )
                """
            )

    def upsert(self, metric: MacroeconomicMetric) -> MacroeconomicMetric:
        start_date = (
            metric.start_date.isoformat()
            if metric.start_date is not None
            else None
        )
        end_date = metric.end_date.isoformat()

        with self._connect() as connection:
            row = connection.execute(
                """
                INSERT INTO macroeconomic_metrics (
                    provider_id,
                    country,
                    measure,
                    value,
                    unit,
                    frequency,
                    start_date,
                    end_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT DO UPDATE SET
                    provider_id = excluded.provider_id,
                    country = excluded.country,
                    measure = excluded.measure,
                    value = excluded.value,
                    unit = excluded.unit,
                    frequency = excluded.frequency,
                    start_date = excluded.start_date,
                    end_date = excluded.end_date,
                    updated_at = CURRENT_TIMESTAMP
                RETURNING
                    id,
                    provider_id,
                    country,
                    measure,
                    value,
                    unit,
                    frequency,
                    start_date,
                    end_date
                """,
                (
                    metric.provider_id,
                    metric.country,
                    metric.measure.value,
                    metric.value,
                    metric.unit,
                    metric.frequency.value,
                    start_date,
                    end_date,
                ),
            ).fetchone()

        return self._to_model(row)

    def get_by_id(self, metric_id: int) -> MacroeconomicMetric | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    id,
                    provider_id,
                    country,
                    measure,
                    value,
                    unit,
                    frequency,
                    start_date,
                    end_date
                FROM macroeconomic_metrics
                WHERE id = ?
                """,
                (metric_id,),
            ).fetchone()

        return self._to_model(row) if row else None

    def get_for_period(
        self,
        country: str,
        frequency: TimeSeriesFrequency,
        start_date: date | None = None,
        end_date: date | None = None,
        measures: list[MacroeconomicMesures] | None = None,
    ) -> list[MacroeconomicMetric]:
        if start_date is None:
            raise ValueError("start_date is required")

        if end_date is not None and start_date > end_date:
            raise ValueError("start_date cannot be after end_date")

        query = """
            SELECT
                id,
                provider_id,
                country,
                measure,
                value,
                unit,
                frequency,
                start_date,
                end_date
            FROM macroeconomic_metrics
            WHERE country = ? COLLATE NOCASE
              AND frequency = ?
        """
        parameters: list[object] = [
            country,
            frequency.value,
        ]

        if end_date is None:
            query += " AND end_date = ?"
            parameters.append(start_date.isoformat())
        else:
            query += " AND end_date >= ?"
            parameters.append(start_date.isoformat())
            query += " AND end_date <= ?"
            parameters.append(end_date.isoformat())

        if measures:
            placeholders = ", ".join("?" for _ in measures)
            query += f" AND measure IN ({placeholders})"
            parameters.extend(measure.value for measure in measures)

        query += " ORDER BY end_date, measure"

        with self._connect() as connection:
            rows = connection.execute(query, parameters).fetchall()

        return [self._to_model(row) for row in rows]

    @staticmethod
    def _to_model(row: object) -> MacroeconomicMetric:
        return MacroeconomicMetric(
            id=row["id"],
            provider_id=row["provider_id"],
            country=row["country"],
            measure=row["measure"],
            value=row["value"],
            unit=row["unit"],
            frequency=row["frequency"],
            start_date=row["start_date"],
            end_date=row["end_date"],
        )
