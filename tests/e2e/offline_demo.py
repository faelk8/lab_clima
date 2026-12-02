"""Etapas da demonstração sintética executadas dentro da imagem ClimateWatch."""

import hashlib
import json
import sys
from datetime import date
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from urllib.request import urlopen

from pyspark.sql import SparkSession

from climatewatch.application.download import download_weather
from climatewatch.application.query_gold import QueryGold
from climatewatch.infrastructure.batch_manifest import BatchManifest
from climatewatch.infrastructure.gold_reader import GoldReader
from climatewatch.infrastructure.weather_http import WeatherHttpClient
from climatewatch.interfaces.cli import load_locations
from climatewatch.interfaces.dashboard import create_handler

LOCATION_ID = "br-sp-sao-paulo"
DAY = "2024-01-01"
VARIABLES = ["temperature_2m", "precipitation"]


class FixtureSource(WeatherHttpClient):
    """Substitui a consulta por um dia completo com valores conhecidos."""

    calls = 0

    def fetch(self, **params):
        self.calls += 1
        assert params["start"] == params["end"] == DAY
        payload = {
            "model": "synthetic-demo",
            "hourly_units": {"temperature_2m": "°C", "precipitation": "mm"},
            "hourly": {
                "time": [f"{DAY}T{hour:02d}:00" for hour in range(24)],
                "precipitation": [1.0] * 24,
                "temperature_2m": [20.0] * 24,
            },
        }
        return json.dumps(payload).encode(), {}


def prepare() -> None:
    """Grava a fixture pela ingestão real e verifica replay e proveniência."""
    source = FixtureSource()
    manifest = BatchManifest(Path("/app/data/state/batches.json"))
    before = manifest.snapshot()
    location = load_locations(Path("/app/config/locations.json"))[LOCATION_ID]
    args = (location, DAY, DAY, VARIABLES, Path("/app/data/raw"), source)
    first = download_weather(*args, manifest=manifest)
    raw = Path(first["raw_path"])
    assert hashlib.sha256(raw.read_bytes()).hexdigest() == first["sha256"]
    assert raw.with_suffix(".manifest.json").is_file()
    second = download_weather(*args, manifest=manifest)
    assert second["batch_replay"] == "hit"
    assert first["sha256"] == second["sha256"]
    assert source.calls == (0 if before else 1)
    entries = manifest.snapshot()
    assert len(entries) == 1
    assert entries[0]["attempts"] == 1
    assert entries[0]["status"] == "succeeded"
    if not before:
        spark = SparkSession.builder.enableHiveSupport().getOrCreate()
        try:
            spark.sql("CREATE DATABASE IF NOT EXISTS climatewatch_f3")
        finally:
            spark.stop()


def verify() -> None:
    """Confere tabelas, leitor Gold e resposta HTTP real no loopback."""
    spark = SparkSession.builder.enableHiveSupport().getOrCreate()
    try:
        tables = {
            name: spark.table(f"climatewatch_f3.{name}").count()
            for name in ("bronze_raw", "silver_observations", "gold_daily", "gold_indicators")
        }
        assert tables == {
            "bronze_raw": 1, "silver_observations": 24, "gold_daily": 1, "gold_indicators": 24,
        }
        query = QueryGold(GoldReader(spark))
        end = date(2024, 1, 2)
        daily = query.daily(LOCATION_ID, date.fromisoformat(DAY), end)
        assert len(daily) == 1
        row = daily[0]
        assert row["local_date"] == date.fromisoformat(DAY)
        facts = {
            key: row[key]
            for key in ("precipitation_mm", "temperature_avg_c", "observed_hours", "expected_hours")
        }
        assert facts == {
            "precipitation_mm": 24.0, "temperature_avg_c": 20.0,
            "observed_hours": 24, "expected_hours": 24,
        }
        indicators = query.indicators(LOCATION_ID, date.fromisoformat(DAY), end)
        assert len(indicators) == 24
        assert [row["precipitation_24h_mm"] for row in indicators] == list(range(1, 25))
        assert indicators[-1]["complete_24h_window"] is True
        handler = create_handler(query, [{"location_id": LOCATION_ID, "name": "São Paulo"}])
        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
            thread = Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                url = f"http://127.0.0.1:{server.server_port}/"
                selected = f"{url}?location={LOCATION_ID}&start={DAY}&end={end}"
                with urlopen(selected, timeout=60) as resp:
                    page = resp.read().decode()
                daily_row = (
                    f"<tr><td>{DAY}</td><td>24.0 mm</td>"
                    "<td>20.0 °C</td><td>24/24</td></tr>"
                )
                assert daily_row in page
                assert "abaixo: 24.0 mm (24/24 horas)" in page
                assert "São Paulo" in page
                with urlopen(f"{url}?start=2024-02-01&end=2024-02-01", timeout=60) as resp:
                    assert "Não há dados Gold" in resp.read().decode()
            finally:
                server.shutdown()
                thread.join()
        # Leva os valores horários e datas ao snapshot para detectar drift no replay.
        snapshot = {"tables": tables, "daily": daily, "indicators": indicators}
        print("F4-06=" + json.dumps(snapshot, default=str, sort_keys=True))
    finally:
        spark.stop()


if __name__ == "__main__":
    {"prepare": prepare, "verify": verify}[sys.argv[1]]()
