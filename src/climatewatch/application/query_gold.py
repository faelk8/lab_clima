"""Casos de uso para leitura de agregados Gold."""

from datetime import date
from typing import Any

from climatewatch.infrastructure.gold_reader import GoldReader


class QueryGold:
    """Valida parâmetros e expõe leitura limitada das tabelas Gold."""

    def __init__(self, reader: GoldReader) -> None:
        self._reader = reader

    def available_periods(self) -> dict[str, tuple[date, date]]:
        """Informa os limites de consulta para cada cidade com dados Gold."""
        return self._reader.available_periods()

    def daily(self, location_id: str, start: date, end: date) -> list[dict[str, Any]]:
        return self._reader.daily(location_id, start, end)

    def daily_page(
        self, location_id: str, start: date, end: date
    ) -> tuple[list[dict[str, Any]], bool]:
        """Retorna os registros visíveis e sinaliza quando o resumo é parcial."""
        return self._reader.daily_page(location_id, start, end)

    def indicators(
        self, location_id: str, start: date, end: date, *, latest: bool = False
    ) -> list[dict[str, Any]]:
        return self._reader.indicators(location_id, start, end, latest=latest)
