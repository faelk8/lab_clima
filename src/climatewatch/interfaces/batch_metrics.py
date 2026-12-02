"""Interface local para relatório agregado do manifesto batch."""

import argparse
import json
from pathlib import Path

from climatewatch.application.batch_metrics import summarize_batches
from climatewatch.infrastructure.batch_manifest import BatchManifest


def main() -> int:
    """Imprime métricas agregadas do manifesto em JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("data/state/batches.json"))
    args = parser.parse_args()
    report = summarize_batches(BatchManifest(args.manifest).snapshot())
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
