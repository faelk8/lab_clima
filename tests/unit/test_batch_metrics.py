"""Testes das fórmulas agregadas do diagnóstico batch."""

from datetime import date
from pathlib import Path

from climatewatch.application.batch_metrics import summarize_batches
from climatewatch.infrastructure.batch_manifest import BatchManifest


def test_summarize_batch_metrics_uses_documented_fields() -> None:
    """Calcula tentativas, duração, bytes e idade histórica com campos presentes."""
    report = summarize_batches(
        [
            {
                "status": "succeeded",
                "attempts": 2,
                "params": {"end": "2026-11-30"},
                "started_at": "2026-12-01T10:00:00+00:00",
                "completed_at": "2026-12-01T10:00:03+00:00",
                "byte_count": 42,
                "execution_metrics": {
                    "http_attempts": 3,
                    "http_retries": 1,
                    "response_bytes": 40,
                },
            },
            {
                "status": "failed",
                "attempts": 1,
                "params": {"end": "2026-12-02"},
            },
        ],
        as_of=date(2026, 12, 2),
    )

    assert report["batch_count"] == 2
    assert report["status_counts"] == {"failed": 1, "succeeded": 1}
    assert report["batch_attempts"] == 3
    assert report["batch_retries"] == 1
    assert report["http_attempts"] == 3
    assert report["http_retries"] == 1
    assert report["response_bytes"] == {
        "count": 1,
        "total": 40,
        "min": 40,
        "mean": 40,
        "max": 40,
    }
    assert report["raw_bytes"] == {
        "count": 1,
        "total": 42,
        "min": 42,
        "mean": 42,
        "max": 42,
    }
    assert report["execution_duration_seconds"]["total"] == 3
    assert report["backfill_age_days"]["mean"] == 1
    assert report["backfill_reference_date"] == "2026-12-02"
    assert "não atraso operacional" in report["definitions"]["backfill_age_days"]
    assert "não registra horário de publicação" in report["definitions"]["operational_delay"]


def test_summarize_missing_metadata_keeps_measurements_unknown(tmp_path: Path) -> None:
    """Dados antigos sem métricas não recebem valores estimados ou zeros artificiais."""
    report = summarize_batches(
        [{"status": "running", "params": {}, "raw_path": str(tmp_path / "missing.json")}],
        as_of=date(2026, 12, 2),
    )

    assert report["batch_attempts"] is None
    assert report["http_attempts"] is None
    assert report["batches_with_http_metrics"] == 0
    assert report["response_bytes"]["count"] == 0
    assert report["response_bytes"]["total"] is None
    assert report["raw_bytes"]["total"] is None
    assert report["execution_duration_seconds"]["total"] is None
    assert report["backfill_age_days"]["total"] is None


def test_missing_manifest_snapshot_does_not_create_files(tmp_path: Path) -> None:
    """Diagnóstico de manifesto ausente não cria o diretório de estado."""
    path = tmp_path / "state" / "batches.json"
    assert BatchManifest(path).snapshot() == []
    assert not path.parent.exists()


def test_explicit_failure_has_duration_until_next_attempt(tmp_path: Path) -> None:
    """Mede a falha observada e descarta seu horário quando o lote é retomado."""
    manifest = BatchManifest(tmp_path / "batches.json")
    params = {"end": "2026-12-02"}
    batch_id, _ = manifest.begin(params)
    failed = manifest.fail(batch_id, "falha simulada")

    assert failed["failed_at"] == failed["updated_at"]
    report = summarize_batches(manifest.snapshot())
    assert report["failed_execution_duration_seconds"]["count"] == 1
    assert report["execution_duration_seconds"]["count"] == 0

    _, retried = manifest.begin(params)
    assert "failed_at" not in retried
    report = summarize_batches(manifest.snapshot())
    assert report["failed_execution_duration_seconds"]["count"] == 0


def test_raw_directory_size_is_not_a_payload_measurement(tmp_path: Path) -> None:
    """A recuperação de tamanho de raw exige um arquivo regular."""
    report = summarize_batches([{"status": "failed", "raw_path": str(tmp_path)}])
    assert report["raw_bytes"]["total"] is None


def test_legacy_raw_uses_observable_sizes(tmp_path: Path) -> None:
    """O tamanho antigo pode referir outro raw após uma falha de refresh."""
    raw_path = tmp_path / "quarantined.json"
    raw_path.write_bytes(b"invalid body!!")
    failed = {"status": "failed", "byte_count": 70, "raw_path": str(raw_path)}
    old_success = {"status": "succeeded", "byte_count": 0}
    assert summarize_batches([failed, old_success])["raw_bytes"]["total"] == 14
    raw_path.unlink()
    assert summarize_batches([failed, old_success])["raw_bytes"]["total"] is None


def test_http_coverage_excludes_empty_and_non_numeric_measurements() -> None:
    """Distingue zero medido de campos ausentes e booleanos."""
    report = summarize_batches([
        {"execution_metrics": {}},
        {"attempts": True, "execution_metrics": {"http_attempts": True, "response_bytes": False}},
        {"execution_metrics": {"http_attempts": 0, "http_retries": 0, "response_bytes": 0}},
    ])
    assert report["batch_attempts"] is None
    assert report["batches_with_http_metrics"] == 1
    assert report["http_attempts"] == 0
    assert report["response_bytes"]["count"] == 1
    assert report["response_bytes"]["total"] == 0
