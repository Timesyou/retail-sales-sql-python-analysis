"""Read source transaction files without mutating the original input."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from .schema import normalise_columns


def load_transactions(path: str | Path) -> pd.DataFrame:
    """Load a CSV or Excel workbook and normalise its column names."""
    source = Path(path)
    if not source.exists():
        raise FileNotFoundError(f"Input dataset not found: {source}")

    suffix = source.suffix.lower()
    if suffix == ".csv":
        raw = pd.read_csv(source, dtype={"InvoiceNo": "string", "StockCode": "string"})
    elif suffix in {".xlsx", ".xlsm"}:
        raw = pd.read_excel(
            source, sheet_name=0,
            dtype={"InvoiceNo": "string", "StockCode": "string"}
        )
    else:
        raise ValueError("Supported input formats are .csv, .xlsx and .xlsm")

    if raw.empty:
        raise ValueError("The input dataset contains no rows")
    return normalise_columns(raw)
