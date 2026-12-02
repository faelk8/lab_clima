"""Testes do adapter HTTP com transporte substituído."""

import json
import sys
from datetime import UTC
from http.client import HTTPResponse
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import pytest

from climatewatch.application.batch_metrics import summarize_batches
from climatewatch.application.download import download_weather
from climatewatch.domain.weather import Location
from climatewatch.infrastructure.batch_manifest import BatchManifest
from climatewatch.infrastructure.http_policy import CachedWeatherClient, ResponseBudgetExceeded
from climatewatch.infrastructure.weather_http import WeatherHttpClient, WeatherSourceError


class Response:
    """Resposta HTTP mínima para mock."""

    status = 200
    headers = {}

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return None

    def read(self, size=-1):
        body = json.dumps({"hourly": {"time": []}}).encode()
        return body if size < 0 else body[:size]


def test_failed_partial_response_reports_observed_bytes(tmp_path: Path) -> None:
    """Registra o tamanho lido de um status inesperado sem persistir o corpo."""

    class PartialResponse(Response):
        status = 206

        def read(self, size: int = -1) -> bytes:
            return b"partial response"

    manifest = BatchManifest(tmp_path / "batches.json")
    output = tmp_path / "raw"
    policy = CachedWeatherClient(WeatherHttpClient(), tmp_path / "cache", max_attempts=1)
    with patch("urllib.request.urlopen", return_value=PartialResponse()):
        with pytest.raises(WeatherSourceError, match="HTTP 206"):
            download_weather(
                Location("x", "X", 0, 0, "UTC"),
                "2024-01-01",
                "2024-01-01",
                ["precipitation"],
                output,
                policy,
                manifest=manifest,
            )
    report = summarize_batches(manifest.snapshot())
    assert report["response_bytes"]["total"] == len(b"partial response")
    assert not output.exists()


def test_json_decoder_limits_preserve_observed_bytes(tmp_path: Path) -> None:
    """Proteções do decodificador mantêm a contagem de um corpo rejeitado."""
    limit = sys.get_int_max_str_digits()
    if limit == 0:
        pytest.skip("o interpretador desativou o limite de conversão de inteiros")
    body = b'{"oversized_integer": ' + b"1" * (limit + 1) + b"}"

    class LargeIntegerResponse(Response):
        def read(self, size: int = -1) -> bytes:
            return body[:size]

    policy = CachedWeatherClient(WeatherHttpClient(), tmp_path / "cache")
    with patch("urllib.request.urlopen", return_value=LargeIntegerResponse()):
        with pytest.raises(WeatherSourceError, match="resposta JSON inválida"):
            policy.fetch(
                latitude=1, longitude=2, start="2024-01-01", end="2024-01-01",
                variables=["precipitation"], timezone_name="UTC",
            )
    assert policy.bytes_downloaded == len(body)


@pytest.mark.parametrize(("chunks", "payload_bytes"), [
    (b"3\r\nhel\r\n4\r\nlo", 5),
    (b"5\r\nhello\r", 5),
])
def test_truncated_response_counts_partial_read_toward_budget(
    tmp_path: Path, chunks: bytes, payload_bytes: int
) -> None:
    """Uma leitura interrompida contabiliza apenas os bytes do payload."""

    class ChunkedSocket:
        def makefile(self, mode: str) -> BytesIO:
            return BytesIO(
                b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"
                + chunks
            )

    response = HTTPResponse(ChunkedSocket())
    response.begin()

    manifest = BatchManifest(tmp_path / "batches.json")
    policy = CachedWeatherClient(WeatherHttpClient(), tmp_path / "cache", max_total_bytes=5)
    location = Location("x", "X", 0, 0, "UTC")
    output = tmp_path / "raw"
    with patch("urllib.request.urlopen", return_value=response) as transport:
        with pytest.raises(WeatherSourceError, match="leitura da resposta incompleta"):
            download_weather(
                location, "2024-01-01", "2024-01-01", ["precipitation"],
                output, policy, manifest=manifest,
            )
        with pytest.raises(ResponseBudgetExceeded):
            download_weather(
                location, "2024-01-02", "2024-01-02", ["precipitation"],
                output, policy, manifest=manifest,
            )
    assert transport.call_count == 1
    report = summarize_batches(manifest.snapshot())
    assert report["response_bytes"]["total"] == payload_bytes
    assert report["http_attempts"] == 1
    assert not output.exists()


def test_body_timeout_preserves_bytes_and_retries(tmp_path: Path) -> None:
    """A tentativa que expira após um chunk mantém seus bytes na soma."""

    class TimeoutStream(BytesIO):
        reads = 0

        def read1(self, size: int = -1) -> bytes:
            self.reads += 1
            if self.reads == 2:
                raise TimeoutError("stream interrompido")
            return super().read1(size)

    class TimeoutSocket:
        def makefile(self, mode: str) -> BytesIO:
            return TimeoutStream(
                b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\n\r\n"
                b"3\r\nabc\r\n4\r\ndefg\r\n0\r\n\r\n"
            )

    timed_out = HTTPResponse(TimeoutSocket())
    timed_out.begin()
    policy = CachedWeatherClient(WeatherHttpClient(), tmp_path / "cache", sleeper=lambda _: None)
    with patch("urllib.request.urlopen", side_effect=[timed_out, Response()]):
        body, _ = policy.fetch(
            latitude=1, longitude=2, start="2024-01-01", end="2024-01-01",
            variables=["precipitation"], timezone_name="UTC",
        )
    assert policy.requests_made == 2
    assert policy.retries_made == 1
    assert policy.bytes_downloaded == len(body) + 3


def test_http_builds_query_and_returns_bytes() -> None:
    """Confere URL parametrizada e bytes preservados."""
    with patch("urllib.request.urlopen", return_value=Response()) as open_url:
        body, metadata = WeatherHttpClient().fetch(
            latitude=1,
            longitude=2,
            start="2024-01-01",
            end="2024-01-01",
            variables=["precipitation"],
            timezone_name="UTC",
        )
    assert json.loads(body) == {"hourly": {"time": []}}
    assert metadata["status"] == 200
    assert "latitude=1" in open_url.call_args.args[0].full_url


def test_http_error_is_translated() -> None:
    """Traduz HTTP 404 para erro de origem identificável."""
    from urllib.error import HTTPError

    import pytest

    from climatewatch.infrastructure.weather_http import WeatherSourceError

    error = HTTPError("https://example.invalid", 404, "not found", {}, None)
    with patch("urllib.request.urlopen", side_effect=error):
        with pytest.raises(WeatherSourceError, match="HTTP 404"):
            WeatherHttpClient().fetch(
                latitude=1,
                longitude=2,
                start="2024-01-01",
                end="2024-01-01",
                variables=["precipitation"],
                timezone_name="UTC",
            )


def test_timeout_is_translated() -> None:
    """Converte timeout em falha explícita de origem."""
    import pytest

    from climatewatch.infrastructure.weather_http import WeatherSourceError

    with patch("urllib.request.urlopen", side_effect=TimeoutError("timeout")):
        with pytest.raises(WeatherSourceError, match="falha consultando"):
            WeatherHttpClient().fetch(
                latitude=1,
                longitude=2,
                start="2024-01-01",
                end="2024-01-01",
                variables=["precipitation"],
                timezone_name="UTC",
            )


def test_invalid_json_is_translated() -> None:
    """Rejeita JSON de resposta malformado."""
    import pytest

    from climatewatch.infrastructure.weather_http import WeatherSourceError

    class InvalidResponse(Response):
        """Resposta HTTP com corpo malformado."""

        def read(self, size: int = -1) -> bytes:
            """Retorna bytes JSON inválidos para o caso de falha."""
            body = b"{"
            return body if size < 0 else body[:size]

    with patch("urllib.request.urlopen", return_value=InvalidResponse()):
        with pytest.raises(WeatherSourceError, match="resposta JSON inválida"):
            WeatherHttpClient().fetch(
                latitude=1,
                longitude=2,
                start="2024-01-01",
                end="2024-01-01",
                variables=["precipitation"],
                timezone_name="UTC",
            )


def test_invalid_utf8_preserves_response_body() -> None:
    """Falha de decoding UTF-8 mantém os bytes recebidos no erro de origem."""
    import pytest

    from climatewatch.infrastructure.weather_http import WeatherSourceError

    class InvalidUtf8Response(Response):
        def read(self, size: int = -1) -> bytes:
            body = b"\xff"
            return body if size < 0 else body[:size]

    with patch("urllib.request.urlopen", return_value=InvalidUtf8Response()):
        with pytest.raises(WeatherSourceError, match="resposta JSON inválida") as caught:
            WeatherHttpClient().fetch(
                latitude=1,
                longitude=2,
                start="2024-01-01",
                end="2024-01-01",
                variables=["precipitation"],
                timezone_name="UTC",
            )
    assert caught.value.body == b"\xff"


def test_policy_passes_remaining_byte_budget_to_http_reader(tmp_path) -> None:
    """O transporte lê no máximo o saldo mais um byte para detectar excesso."""

    class SizedResponse:
        status = 200
        headers = {}

        def __init__(self, body: bytes) -> None:
            self.body = body
            self.read_sizes = []

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return None

        def read(self, size=-1):
            self.read_sizes.append(size)
            return self.body if size < 0 else self.body[:size]

    first = SizedResponse(b'{"a":1}')
    oversized = SizedResponse(b"x" * 1014)
    with patch("urllib.request.urlopen", side_effect=[first, oversized]) as open_url:
        policy = CachedWeatherClient(
            WeatherHttpClient(max_response_bytes=1024),
            tmp_path,
            max_response_bytes=8,
            max_total_bytes=10,
            max_attempts=1,
        )
        common_params = {
            "latitude": 1,
            "longitude": 2,
            "end": "2024-01-01",
            "variables": ["precipitation"],
            "timezone_name": "UTC",
        }
        policy.fetch(start="2024-01-01", **common_params)
        with pytest.raises(WeatherSourceError, match="limite de bytes"):
            policy.fetch(start="2024-01-02", **common_params)

        assert first.read_sizes == [9]
        assert oversized.read_sizes == [4]
        assert policy.bytes_downloaded == 11
        with pytest.raises(ResponseBudgetExceeded):
            policy.fetch(start="2024-01-03", **common_params)
        assert open_url.call_count == 2


def test_http_date_retry_after_is_parsed() -> None:
    """Lê Retry-After em formato de data HTTP."""
    from datetime import datetime, timedelta
    from email.utils import format_datetime
    from urllib.error import HTTPError

    import pytest

    from climatewatch.infrastructure.weather_http import WeatherSourceError

    future = datetime.now(UTC) + timedelta(seconds=6)
    error = HTTPError(
        "https://example.invalid",
        429,
        "rate limited",
        {"Retry-After": format_datetime(future, usegmt=True)},
        None,
    )
    with patch("urllib.request.urlopen", side_effect=error):
        with pytest.raises(WeatherSourceError) as caught:
            WeatherHttpClient().fetch(
                latitude=1,
                longitude=2,
                start="2024-01-01",
                end="2024-01-01",
                variables=["precipitation"],
                timezone_name="UTC",
            )
    assert caught.value.retry_after is not None
    assert 0 < caught.value.retry_after <= 6
