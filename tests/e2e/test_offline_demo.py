"""Executa o fluxo de estudo e replay em Docker sem rede externa."""

import json
import os
import shutil
import subprocess
from pathlib import Path
from uuid import uuid4

import pytest

ROOT = Path(__file__).resolve().parents[2]
RUNNER = "tests/e2e/offline_demo.py"
SPEC = "/app/spark-pipeline.yml"


def _build_context(directory: Path) -> None:
    """Prepara uma árvore explícita sem dados, credenciais ou caches do checkout."""
    directory.mkdir()
    inputs = [
        ROOT / name for name in (
            "Dockerfile", "pyproject.toml", "poetry.lock", "spark-pipeline.yml",
            "config/locations.json", "config/spark/hive-site.xml", RUNNER,
        )
    ]
    inputs.extend((ROOT / "src" / "climatewatch").rglob("*.py"))
    inputs.extend((ROOT / "src" / "climatewatch" / "pipelines").glob("*.sql"))
    for source in inputs:
        target = directory / source.relative_to(ROOT)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def _docker(*args: str) -> str:
    result = subprocess.run(
        ["docker", *args], cwd=ROOT, capture_output=True, text=True, timeout=600, check=False,
    )
    assert result.returncode == 0, (result.stdout + result.stderr)[-8000:]
    return result.stdout


@pytest.mark.integration
@pytest.mark.skipif(
    os.getenv("CLIMATEWATCH_F4_E2E") != "1" or shutil.which("docker") is None,
    reason="requer Docker (CLIMATEWATCH_F4_E2E=1)",
)
def test_offline_pipeline_to_dashboard_and_replay(tmp_path: Path) -> None:
    """Valida fixture, pipeline SDP, leitor e UI em volume temporário exclusivo."""
    image_file = tmp_path / "image"
    context = tmp_path / "build-context"
    _build_context(context)
    _docker("build", "--iidfile", str(image_file), str(context))
    image = image_file.read_text().strip()
    volume = f"climatewatch-f4-06-{uuid4().hex}"
    _docker("volume", "create", volume)
    try:
        uid = _docker(
            "run", "--rm", "--network", "none", "--entrypoint", "id", image, "-u",
        ).strip()
        gid = _docker(
            "run", "--rm", "--network", "none", "--entrypoint", "id", image, "-g",
        ).strip()
        assert int(uid) > 0, "o fluxo E2E deve executar como usuário não-root"
        assert int(gid) > 0, "o fluxo E2E deve executar com grupo não privilegiado"
        _docker(
            "run", "--rm", "--network", "none", "--user", "0:0", "--mount",
            f"type=volume,source={volume},target=/app/data,volume-nocopy",
            image, "chown", f"{uid}:{gid}", "/app/data",
        )

        def isolated(*args: str) -> str:
            return _docker(
                "run", "--rm", "--network", "none", "--hostname", "climatewatch-offline",
                "--add-host", "climatewatch-offline:127.0.0.1", "--mount",
                f"type=volume,source={volume},target=/app/data,volume-nocopy",
                "-e", "SPARK_LOCAL_IP=127.0.0.1", "-e", "SPARK_CONF_DIR=/app/config/spark",
                "-e", "PYSPARK_SUBMIT_ARGS=--conf spark.sql.catalogImplementation=hive "
                "--conf spark.sql.warehouse.dir="
                "file:///app/data/warehouse/f3/warehouse pyspark-shell",
                image, *args,
            )

        def snapshot() -> dict:
            output = isolated("python", RUNNER, "verify")
            return json.loads(
                next(line.removeprefix("F4-06=") for line in output.splitlines()
                     if line.startswith("F4-06="))
            )

        isolated("python", RUNNER, "prepare")
        isolated("spark-pipelines", "dry-run", "--spec", SPEC)
        isolated("spark-pipelines", "run", "--spec", SPEC)
        initial = snapshot()
        isolated("python", RUNNER, "prepare")
        isolated("spark-pipelines", "run", "--spec", SPEC)
        assert snapshot() == initial
    finally:
        _docker("volume", "rm", volume)
