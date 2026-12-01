"""Top-level pipeline orchestration with input provenance."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from .cleaning import prepare_transactions
from .ingest import load_transactions
from .reporting import create_outputs
from .warehouse import write_warehouse


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run_pipeline(
    input_path: str | Path, database_path: str | Path, output_dir: str | Path
) -> dict[str, object]:
    source = Path(input_path).expanduser().resolve()
    if not source.is_file():
        raise FileNotFoundError(f"Input dataset not found: {source}")

    raw = load_transactions(source)
    cleaned, audit = prepare_transactions(raw)
    report = create_outputs(cleaned, audit, output_dir)
    provenance = {
        "source_file_name": source.name,
        "source_file_sha256": _sha256(source),
        "source_file_bytes": source.stat().st_size,
        "run_timestamp_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "pandas_version": pd.__version__,
    }
    report["provenance"] = provenance
    summary_path = Path(output_dir) / "summary.json"
    summary_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    write_warehouse(cleaned, database_path, {**audit, **provenance})
    return report
