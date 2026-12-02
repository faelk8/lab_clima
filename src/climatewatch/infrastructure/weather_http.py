"""Adapter HTTP simples sem dependências externas."""

import json
import urllib.error
import urllib.parse
import urllib.request
from http.client import HTTPException, HTTPResponse, IncompleteRead
from typing import Any


class WeatherSourceError(RuntimeError):
    """Falha HTTP que preserva status e cabeçalho para política de retry."""

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        retry_after: float | None = None,
        body: bytes | None = None,
        *,
        bytes_read: int | None = None,
    ) -> None:
        """Guarda metadados de retry quando a origem os fornece."""
        super().__init__(message)
        self.status_code = status_code
        self.retry_after = retry_after
        self.body = body
        self.bytes_read = bytes_read if bytes_read is not None else len(body) if body else 0


class WeatherHttpClient:
    """Cliente Open-Meteo histórico com timeout configurável."""

    endpoint = "https://archive-api.open-meteo.com/v1/archive"

    def __init__(
        self, timeout_seconds: float = 15.0, max_response_bytes: int = 10 * 1024 * 1024
    ) -> None:
        """Define tempo máximo de espera por resposta."""
        if timeout_seconds <= 0 or max_response_bytes < 1:
            raise ValueError("timeout e limite de bytes precisam ser positivos")
        self.timeout_seconds = timeout_seconds
        self.max_response_bytes = max_response_bytes

    def fetch(
        self,
        *,
        latitude: float,
        longitude: float,
        start: str,
        end: str,
        variables: list[str],
        timezone_name: str,
        max_response_bytes: int | None = None,
    ) -> tuple[bytes, dict[str, Any]]:
        """Busca payload histórico e retorna bytes íntegros e metadados seguros."""
        response_limit = (
            self.max_response_bytes
            if max_response_bytes is None
            else min(self.max_response_bytes, max_response_bytes)
        )
        if response_limit < 1:
            raise ValueError("max_response_bytes precisa ser positivo")
        query = urllib.parse.urlencode(
            {
                "latitude": latitude,
                "longitude": longitude,
                "start_date": start,
                "end_date": end,
                "hourly": ",".join(variables),
                "timezone": timezone_name,
            }
        )
        request = urllib.request.Request(
            f"{self.endpoint}?{query}", headers={"User-Agent": "ClimateWatch/0.1"}
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout_seconds) as response:
                content_length = response.headers.get("Content-Length")
                if content_length and int(content_length) > response_limit:
                    raise WeatherSourceError("resposta excede limite de bytes", response.status)
                body = _read_bounded_body(response, response_limit + 1)
                if len(body) > response_limit:
                    raise WeatherSourceError(
                        "resposta excede limite de bytes", response.status, body=body
                    )
                if response.status != 200:
                    raise WeatherSourceError(
                        f"origem retornou HTTP {response.status}", bytes_read=len(body)
                    )
                try:
                    payload = json.loads(body)
                except (ValueError, RecursionError) as exc:
                    raise WeatherSourceError(
                        "resposta JSON inválida", response.status, body=body
                    ) from exc
                if not isinstance(payload, dict):
                    raise WeatherSourceError(
                        "resposta JSON deve ser objeto", response.status, body=body
                    )
                return body, {"status": response.status, "url": request.full_url}
        except urllib.error.HTTPError as exc:
            retry_after = _retry_after_seconds(
                exc.headers.get("Retry-After") if exc.headers else None
            )
            raise WeatherSourceError(
                f"origem retornou HTTP {exc.code}", exc.code, retry_after
            ) from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            raise WeatherSourceError(f"falha consultando origem climática: {exc}") from exc


def _read_bounded_body(response: HTTPResponse, limit: int) -> bytes:
    """Coleta payload por leituras curtas para preservar a medição em falhas."""
    body = bytearray()
    try:
        if not isinstance(response, HTTPResponse):
            return response.read(limit)
        while len(body) < limit:
            chunk = response.read1(min(64 * 1024, limit - len(body)))
            if not chunk:
                break
            body.extend(chunk)
    except IncompleteRead as exc:
        # HTTPResponse.read1 já devolve cada trecho de payload. Uma exceção
        # durante a leitura do próximo delimitador pode conter bytes de framing.
        partial_size = 0 if isinstance(response, HTTPResponse) else len(exc.partial)
        raise WeatherSourceError(
            "leitura da resposta incompleta",
            response.status,
            bytes_read=len(body) + partial_size,
        ) from exc
    except TimeoutError as exc:
        raise WeatherSourceError(
            "tempo limite ao ler a resposta climática", bytes_read=len(body)
        ) from exc
    except (HTTPException, OSError) as exc:
        raise WeatherSourceError(
            "falha ao ler a resposta climática", response.status, bytes_read=len(body)
        ) from exc
    return bytes(body)


def _retry_after_seconds(value: str | None) -> float | None:
    """Interpreta Retry-After como segundos ou data HTTP."""
    if value is None:
        return None
    from datetime import datetime, timezone
    from email.utils import parsedate_to_datetime

    try:
        return max(0.0, float(value))
    except ValueError:
        try:
            date = parsedate_to_datetime(value)
            if date.tzinfo is None:
                date = date.replace(tzinfo=timezone.utc)
            return max(0.0, (date - datetime.now(timezone.utc)).total_seconds())
        except (TypeError, ValueError, OverflowError):
            return None
