"""Input schema and validation helpers for the UCI Online Retail dataset."""

from __future__ import annotations

import re

import pandas as pd

COLUMN_ALIASES = {
    "invoiceno": "invoice_no", "invoice_no": "invoice_no",
    "stockcode": "stock_code", "stock_code": "stock_code",
    "description": "description", "quantity": "quantity",
    "invoicedate": "invoice_date", "invoice_date": "invoice_date",
    "unitprice": "unit_price", "unit_price": "unit_price",
    "customerid": "customer_id", "customer_id": "customer_id",
    "country": "country",
}
REQUIRED_COLUMNS = {
    "invoice_no", "stock_code", "description", "quantity",
    "invoice_date", "unit_price", "customer_id", "country",
}


def normalise_column_name(value: object) -> str:
    """Convert common source headings to stable snake_case names."""
    text = re.sub(r"[^a-z0-9]+", "_", str(value).strip().lower()).strip("_")
    return COLUMN_ALIASES.get(text, text)


def normalise_columns(frame: pd.DataFrame) -> pd.DataFrame:
    """Return a copy with standard column names and reject ambiguous duplicates."""
    result = frame.copy()
    result.columns = [normalise_column_name(column) for column in result.columns]
    duplicates = result.columns[result.columns.duplicated()].tolist()
    if duplicates:
        raise ValueError(f"Duplicate columns after normalisation: {sorted(set(duplicates))}")
    missing = sorted(REQUIRED_COLUMNS.difference(result.columns))
    if missing:
        raise ValueError("Input is missing required Online Retail columns: " + ", ".join(missing))
    return result[list(sorted(REQUIRED_COLUMNS))]
