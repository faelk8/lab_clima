"""Leitor limitado para as tabelas Gold materializadas pelo SDP."""

from datetime import date
from typing import Any

from pyspark.sql import DataFrame, SparkSession
from pyspark.sql.functions import col, lit, to_date
from pyspark.sql.functions import max as max_
from pyspark.sql.functions import min as min_

GOLD_DAILY = "spark_catalog.climatewatch_f3.gold_daily"
GOLD_INDICATORS = "spark_catalog.climatewatch_f3.gold_indicators"
MAX_ROWS = 10_000


class GoldReader:
    """Consulta exclusivamente Gold, aplicando filtros antes do limite."""

    def __init__(self, spark: SparkSession, max_rows: int = MAX_ROWS) -> None:
        if not 1 <= max_rows <= MAX_ROWS:
            raise ValueError(f"max_rows deve estar entre 1 e {MAX_ROWS}")
        self._spark = spark
        self._max_rows = max_rows

    def available_periods(self) -> dict[str, tuple[date, date]]:
        """Retorna as primeiras e últimas datas Gold disponíveis por cidade."""
        frame = self._table(GOLD_DAILY)
        if frame is None:
            return {}
        rows = (
            frame.where(col("local_date").isNotNull())
            .groupBy("location_id")
            .agg(min_("local_date").alias("first_day"), max_("local_date").alias("last_day"))
            .collect()
        )
        return {row.location_id: (row.first_day, row.last_day) for row in rows}

    def daily(
        self, location_id: str, start: date, end: date
    ) -> list[dict[str, Any]]:
        """Retorna agregados diários locais em ordem, limitados a max_rows."""
        return self._daily(location_id, start, end, self._max_rows)

    def daily_page(
        self, location_id: str, start: date, end: date
    ) -> tuple[list[dict[str, Any]], bool]:
        """Retorna a primeira página e informa se existem mais registros."""
        rows = self._daily(location_id, start, end, self._max_rows + 1)
        return rows[:self._max_rows], len(rows) > self._max_rows

    def _daily(
        self, location_id: str, start: date, end: date, limit: int
    ) -> list[dict[str, Any]]:
        _validate_query(location_id, start, end)
        frame = self._table(GOLD_DAILY)
        if frame is None:
            return []
        rows = (
            frame.where(
                (col("location_id") == lit(location_id))
                & (col("local_date") >= lit(start))
                & (col("local_date") <= lit(end))
            )
            .orderBy("local_date", "source", "model")
            .limit(limit)
            .collect()
        )
        return [row.asDict(recursive=True) for row in rows]

    def indicators(
        self, location_id: str, start: date, end: date, *, latest: bool = False
    ) -> list[dict[str, Any]]:
        """Retorna indicadores no período civil da cidade ou somente o mais recente."""
        _validate_query(location_id, start, end)
        frame = self._table(GOLD_INDICATORS)
        if frame is None:
            return []
        day = to_date(col("local_time"))
        filtered = frame.where(
            (col("location_id") == lit(location_id)) & (day >= lit(start)) & (day <= lit(end))
        )
        timestamp = col("observed_at_utc").desc() if latest else col("observed_at_utc").asc()
        rows = filtered.orderBy(timestamp, "source", "model").limit(
            1 if latest else self._max_rows
        ).collect()
        return [row.asDict(recursive=True) for row in rows]

    def _table(self, table: str) -> DataFrame | None:
        if not self._spark.catalog.tableExists(table):
            return None
        return self._spark.table(table)


def _validate_query(location_id: str, start: date, end: date) -> None:
    if not location_id.strip():
        raise ValueError("location_id não pode ser vazio")
    if end < start:
        raise ValueError("end deve ser igual ou posterior a start")
