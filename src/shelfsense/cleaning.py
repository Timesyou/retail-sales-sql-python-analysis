"""Transparent row-level classification; questionable rows are retained for audit."""

from __future__ import annotations

import pandas as pd


def prepare_transactions(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    """Type and classify each row as sale, return, cancellation or invalid.

    Exact duplicate rows are flagged but never silently deleted. Rows with missing
    customer IDs remain eligible for sales reporting; only customer-level analysis
    excludes them.
    """
    frame = raw.copy()
    source_rows = len(frame)

    frame["invoice_no"] = frame["invoice_no"].astype("string").str.strip()
    frame["stock_code"] = frame["stock_code"].astype("string").str.strip()
    frame["description"] = frame["description"].astype("string").str.strip()
    frame["country"] = frame["country"].astype("string").str.strip()
    frame["customer_id"] = pd.to_numeric(frame["customer_id"], errors="coerce").astype("Int64")
    frame["quantity"] = pd.to_numeric(frame["quantity"], errors="coerce")
    frame["unit_price"] = pd.to_numeric(frame["unit_price"], errors="coerce")
    frame["invoice_date"] = pd.to_datetime(
        frame["invoice_date"], errors="coerce", dayfirst=True
    )

    frame["description"] = frame["description"].fillna("UNKNOWN DESCRIPTION").replace(
        "", "UNKNOWN DESCRIPTION"
    )
    frame["country"] = frame["country"].fillna("UNKNOWN COUNTRY").replace(
        "", "UNKNOWN COUNTRY"
    )

    cancellation = frame["invoice_no"].str.upper().str.startswith("C", na=False)
    missing_core = (
        frame["invoice_no"].isna()
        | frame["stock_code"].isna()
        | frame["quantity"].isna()
        | frame["unit_price"].isna()
        | frame["invoice_date"].isna()
    )
    return_line = frame["quantity"].lt(0) & ~cancellation
    zero_quantity = frame["quantity"].eq(0)
    non_positive_price = frame["unit_price"].le(0)

    frame["line_status"] = "sale"
    frame.loc[return_line, "line_status"] = "return"
    frame.loc[cancellation, "line_status"] = "cancellation"
    frame.loc[zero_quantity | non_positive_price | missing_core, "line_status"] = "invalid"
    frame.loc[cancellation & ~missing_core, "line_status"] = "cancellation"

    frame["line_revenue"] = (frame["quantity"] * frame["unit_price"]).round(2)
    frame["is_exact_duplicate"] = frame.duplicated(keep="first")
    frame["is_sales_line"] = frame["line_status"].eq("sale")

    counts = frame["line_status"].value_counts().to_dict()
    audit = {
        "source_rows": int(source_rows),
        "sale_rows": int(counts.get("sale", 0)),
        "return_rows": int(counts.get("return", 0)),
        "cancellation_rows": int(counts.get("cancellation", 0)),
        "invalid_rows": int(counts.get("invalid", 0)),
        "exact_duplicate_rows_flagged": int(frame["is_exact_duplicate"].sum()),
        "rows_missing_customer_id": int(frame["customer_id"].isna().sum()),
    }
    return frame, audit
