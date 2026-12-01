"""Persist the auditable cleaned rows and analysis tables to SQLite."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

from .analytics import (
    country_performance, customer_rfm, monthly_sales, product_performance, sales_rows,
)


def write_warehouse(
    frame: pd.DataFrame,
    database_path: str | Path,
    audit: dict[str, object],
) -> None:
    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    export = frame.copy()
    export["invoice_date"] = export["invoice_date"].astype("string")
    export["customer_id"] = export["customer_id"].astype("string")

    with sqlite3.connect(path) as connection:
        export.to_sql("transaction_lines", connection, if_exists="replace", index=False)
        sales_rows(frame).assign(
            invoice_date=lambda data: data["invoice_date"].astype("string"),
            customer_id=lambda data: data["customer_id"].astype("string"),
        ).to_sql("sales_lines", connection, if_exists="replace", index=False)
        monthly_sales(frame).to_sql("monthly_sales", connection, if_exists="replace", index=False)
        country_performance(frame).to_sql(
            "country_performance", connection, if_exists="replace", index=False
        )
        product_performance(frame).to_sql(
            "product_performance", connection, if_exists="replace", index=False
        )
        customer_rfm(frame).to_sql("customer_rfm", connection, if_exists="replace", index=False)
        connection.execute(
            "CREATE TABLE IF NOT EXISTS run_metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL)"
        )
        connection.execute("DELETE FROM run_metadata")
        connection.executemany(
            "INSERT INTO run_metadata(key, value) VALUES (?, ?)",
            [(key, json.dumps(value)) for key, value in audit.items()],
        )
        connection.commit()
