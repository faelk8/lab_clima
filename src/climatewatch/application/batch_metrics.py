"""Agrega métricas observadas do manifesto de ingestão batch."""

from collections import Counter
from datetime import UTC, date, datetime
from pathlib import Path
from stat import S_ISREG
from statistics import mean
from typing import Any


def summarize_batches(
    entries: list[dict[str, Any]], *, as_of: date | None = None
) -> dict[str, Any]:
    """Calcula contagens e estatísticas sem completar metadados ausentes."""
    generated_at = datetime.now(UTC)
    report_date = as_of or generated_at.date()
    status_counts = Counter(str(entry.get("status", "unknown")) for entry in entries)
    durations: list[float] = []
    failed_durations: list[float] = []
    backfill_ages: list[int] = []
    raw_byte_counts: list[int] = []
    response_byte_counts: list[int] = []
    http_attempts: list[int] = []
    http_retries: list[int] = []
    batches_with_http_metrics = 0

    for entry in entries:
        started = _timestamp(entry.get("started_at"))
        completed = _timestamp(entry.get("completed_at"))
        if (
            entry.get("status") == "succeeded"
            and started is not None
            and completed is not None
            and completed >= started
        ):
            durations.append((completed - started).total_seconds())
        failed = _timestamp(entry.get("failed_at"))
        if entry.get("status") == "failed" and started and failed and failed >= started:
            failed_durations.append((failed - started).total_seconds())

        params = entry.get("params")
        if isinstance(params, dict):
            end_date = _date(params.get("end"))
            if end_date is not None and end_date <= report_date:
                backfill_ages.append((report_date - end_date).days)

        byte_count = entry.get("byte_count")
        digest = entry.get("sha256")
        measured_raw = isinstance(digest, str) and entry.get("byte_count_sha256") == digest
        legacy_success = entry.get("status") == "succeeded"
        if type(byte_count) is int and (
            (measured_raw and byte_count >= 0) or (legacy_success and byte_count > 0)
        ):
            raw_byte_counts.append(byte_count)
        else:
            raw_path = entry.get("raw_path")
            if isinstance(raw_path, str):
                try:
                    raw_info = Path(raw_path).stat()
                    if S_ISREG(raw_info.st_mode):
                        raw_byte_counts.append(raw_info.st_size)
                except OSError:
                    pass

        execution = entry.get("execution_metrics")
        if isinstance(execution, dict):
            attempts = execution.get("http_attempts")
            retries = execution.get("http_retries")
            response_bytes = execution.get("response_bytes")
            if type(attempts) is int and attempts >= 0:
                http_attempts.append(attempts)
                batches_with_http_metrics += 1
            if type(retries) is int and retries >= 0:
                http_retries.append(retries)
            if type(response_bytes) is int and response_bytes >= 0:
                response_byte_counts.append(response_bytes)

    known_app_attempts = [
        entry["attempts"]
        for entry in entries
        if type(entry.get("attempts")) is int and entry["attempts"] >= 0
    ]
    return {
        "generated_at": generated_at.isoformat(),
        "backfill_reference_date": report_date.isoformat(),
        "batch_count": len(entries),
        "status_counts": dict(sorted(status_counts.items())),
        "batch_attempts": sum(known_app_attempts) if known_app_attempts else None,
        "batch_retries": (
            sum(max(attempts - 1, 0) for attempts in known_app_attempts)
            if known_app_attempts
            else None
        ),
        "http_attempts": sum(http_attempts) if http_attempts else None,
        "http_retries": sum(http_retries) if http_retries else None,
        "batches_with_http_metrics": batches_with_http_metrics,
        "response_bytes": _summary(response_byte_counts),
        "raw_bytes": _summary(raw_byte_counts),
        "execution_duration_seconds": _summary(durations),
        "failed_execution_duration_seconds": _summary(failed_durations),
        "backfill_age_days": _summary(backfill_ages),
        "definitions": {
            "batch_attempts": "Soma de attempts persistido por lote.",
            "batch_retries": "Soma de max(attempts - 1, 0); repetição do lote, não retry HTTP.",
            "http_attempts": "Tentativas de transporte observadas em todas as execuções medidas.",
            "http_retries": "Chamadas HTTP adicionais efetivamente iniciadas pela política.",
            "batches_with_http_metrics": "Lotes com contagem de tentativas HTTP medida.",
            "response_bytes": (
                "Bytes recebidos e contados pela política HTTP durante as tentativas observadas."
            ),
            "raw_bytes": (
                "Soma de tamanhos confirmados pelo manifesto ou pelo arquivo raw disponível."
            ),
            "execution_duration_seconds": (
                "completed_at - started_at para lotes concluídos com timestamps válidos."
            ),
            "failed_execution_duration_seconds": (
                "failed_at - started_at para a tentativa registrada como falha explícita."
            ),
            "backfill_age_days": (
                "Dias entre a data final inclusiva solicitada e backfill_reference_date; "
                "idade de dado histórico, não atraso operacional."
            ),
            "operational_delay": (
                "Não calculado: manifesto não registra horário de publicação da fonte "
                "nem agenda esperada."
            ),
        },
    }


def _summary(values: list[int] | list[float]) -> dict[str, int | float | None]:
    """Resume medições conhecidas; nulo representa ausência de observação."""
    if not values:
        return {"count": 0, "total": None, "min": None, "mean": None, "max": None}
    return {
        "count": len(values),
        "total": sum(values),
        "min": min(values),
        "mean": mean(values),
        "max": max(values),
    }


def _timestamp(value: Any) -> datetime | None:
    """Interpreta timestamp ISO com fuso explícito."""
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(UTC)


def _date(value: Any) -> date | None:
    """Interpreta uma data de janela no formato ISO."""
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None
