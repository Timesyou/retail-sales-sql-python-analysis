from pathlib import Path
import sqlite3

import pandas as pd

from shelfsense.analytics import build_kpis, customer_rfm, monthly_sales
from shelfsense.cleaning import prepare_transactions
from shelfsense.ingest import load_transactions
from shelfsense.pipeline import run_pipeline

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "retail_sample.csv"


def test_ingest_normalises_source_columns():
    frame = load_transactions(FIXTURE)
    assert set(frame.columns) == {
        "invoice_no", "stock_code", "description", "quantity",
        "invoice_date", "unit_price", "customer_id", "country",
    }
    assert len(frame) == 10


def test_cleaning_keeps_sales_returns_and_cancellations_auditable():
    raw = load_transactions(FIXTURE)
    cleaned, audit = prepare_transactions(raw)
    assert audit["source_rows"] == 10
    assert audit["sale_rows"] == 6
    assert audit["return_rows"] == 1
    assert audit["cancellation_rows"] == 1
    assert audit["invalid_rows"] == 2
    assert cleaned["is_exact_duplicate"].sum() == 0
    assert cleaned.loc[cleaned["invoice_no"] == "100005", "is_sales_line"].item()


def test_kpis_use_sales_rows_only():
    cleaned, _ = prepare_transactions(load_transactions(FIXTURE))
    kpis = build_kpis(cleaned)
    assert kpis["gross_sales_revenue"] == 66.0
    assert kpis["sales_invoice_count"] == 5
    assert kpis["units_sold"] == 13
    assert kpis["identified_customers"] == 3
    assert kpis["average_invoice_value"] == 13.2


def test_monthly_sales_and_rfm_are_reproducible():
    cleaned, _ = prepare_transactions(load_transactions(FIXTURE))
    monthly = monthly_sales(cleaned)
    rfm = customer_rfm(cleaned)
    assert monthly.loc[0, "month"] == "2010-12"
    assert round(monthly.loc[0, "revenue"], 2) == 66.0
    assert rfm["customer_id"].nunique() == 3
    assert set(rfm["segment"]).issubset(
        {"High value", "Loyal / growing", "Potential", "Needs attention"}
    )


def test_pipeline_writes_sqlite_and_reports(tmp_path):
    database = tmp_path / "warehouse.sqlite"
    reports = tmp_path / "reports"
    report = run_pipeline(FIXTURE, database, reports)
    assert report["kpis"]["gross_sales_revenue"] == 66.0
    assert (reports / "summary.json").is_file()
    assert (reports / "monthly_revenue.png").is_file()
    with sqlite3.connect(database) as connection:
        count = connection.execute("SELECT COUNT(*) FROM transaction_lines").fetchone()[0]
        revenue = connection.execute("SELECT ROUND(SUM(line_revenue), 2) FROM sales_lines").fetchone()[0]
        metadata = dict(connection.execute("SELECT key, value FROM run_metadata").fetchall())
    assert count == 10
    assert revenue == 66.0
    assert "source_file_sha256" in metadata


def test_exact_duplicate_rows_are_flagged_not_deleted():
    raw = load_transactions(FIXTURE)
    duplicated = pd.concat([raw, raw.iloc[[0]]], ignore_index=True)
    cleaned, audit = prepare_transactions(duplicated)
    assert len(cleaned) == 11
    assert audit["exact_duplicate_rows_flagged"] == 1


def test_excel_input_is_supported(tmp_path):
    raw = load_transactions(FIXTURE)
    workbook = tmp_path / "retail.xlsx"
    raw.to_excel(workbook, index=False)
    loaded = load_transactions(workbook)
    assert len(loaded) == 10
    assert "invoice_no" in loaded.columns
