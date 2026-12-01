"""Business metrics derived from classified transaction rows."""

from __future__ import annotations

import pandas as pd


def sales_rows(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.loc[frame["is_sales_line"]].copy()


def build_kpis(frame: pd.DataFrame) -> dict[str, object]:
    sales = sales_rows(frame)
    if sales.empty:
        return {
            "gross_sales_revenue": 0.0, "sales_invoice_count": 0, "units_sold": 0,
            "identified_customers": 0, "average_invoice_value": 0.0,
            "first_sale_date": None, "last_sale_date": None,
        }
    invoice_totals = sales.groupby("invoice_no")["line_revenue"].sum()
    return {
        "gross_sales_revenue": round(float(sales["line_revenue"].sum()), 2),
        "sales_invoice_count": int(sales["invoice_no"].nunique()),
        "units_sold": int(sales["quantity"].sum()),
        "identified_customers": int(sales["customer_id"].nunique(dropna=True)),
        "average_invoice_value": round(float(invoice_totals.mean()), 2),
        "first_sale_date": sales["invoice_date"].min().date().isoformat(),
        "last_sale_date": sales["invoice_date"].max().date().isoformat(),
    }


def monthly_sales(frame: pd.DataFrame) -> pd.DataFrame:
    sales = sales_rows(frame)
    if sales.empty:
        return pd.DataFrame(columns=["month", "revenue", "invoices", "units"])
    sales["month"] = sales["invoice_date"].dt.to_period("M").astype(str)
    return (
        sales.groupby("month", as_index=False)
        .agg(revenue=("line_revenue", "sum"), invoices=("invoice_no", "nunique"),
             units=("quantity", "sum"))
        .sort_values("month")
        .reset_index(drop=True)
        .assign(revenue=lambda x: x["revenue"].round(2))
    )


def country_performance(frame: pd.DataFrame) -> pd.DataFrame:
    sales = sales_rows(frame)
    if sales.empty:
        return pd.DataFrame(columns=["country", "revenue", "invoices", "customers"])
    return (
        sales.groupby("country", as_index=False)
        .agg(revenue=("line_revenue", "sum"), invoices=("invoice_no", "nunique"),
             customers=("customer_id", "nunique"))
        .sort_values("revenue", ascending=False)
        .reset_index(drop=True)
        .assign(revenue=lambda x: x["revenue"].round(2))
    )


def product_performance(frame: pd.DataFrame, limit: int = 20) -> pd.DataFrame:
    sales = sales_rows(frame)
    if sales.empty:
        return pd.DataFrame(columns=["stock_code", "description", "revenue", "units", "invoices"])
    return (
        sales.groupby(["stock_code", "description"], as_index=False)
        .agg(revenue=("line_revenue", "sum"), units=("quantity", "sum"),
             invoices=("invoice_no", "nunique"))
        .sort_values(["revenue", "units"], ascending=False)
        .head(limit)
        .reset_index(drop=True)
        .assign(revenue=lambda x: x["revenue"].round(2))
    )


def customer_rfm(frame: pd.DataFrame) -> pd.DataFrame:
    """Calculate transparent Recency/Frequency/Monetary features for known IDs."""
    sales = sales_rows(frame).dropna(subset=["customer_id"]).copy()
    columns = ["customer_id", "recency_days", "frequency", "monetary", "segment"]
    if sales.empty:
        return pd.DataFrame(columns=columns)

    snapshot = sales["invoice_date"].max().normalize() + pd.Timedelta(days=1)
    grouped = sales.groupby("customer_id").agg(
        last_purchase=("invoice_date", "max"),
        frequency=("invoice_no", "nunique"),
        monetary=("line_revenue", "sum"),
    )
    grouped["recency_days"] = (
        snapshot - grouped["last_purchase"].dt.normalize()
    ).dt.days
    recency_rank = grouped["recency_days"].rank(method="average", pct=True, ascending=True)
    frequency_rank = grouped["frequency"].rank(method="average", pct=True)
    monetary_rank = grouped["monetary"].rank(method="average", pct=True)
    score = (1 - recency_rank + frequency_rank + monetary_rank) / 3
    grouped["segment"] = "Needs attention"
    grouped.loc[score >= 0.80, "segment"] = "High value"
    grouped.loc[(score >= 0.55) & (score < 0.80), "segment"] = "Loyal / growing"
    grouped.loc[(score >= 0.30) & (score < 0.55), "segment"] = "Potential"
    result = grouped.reset_index()[columns]
    result["customer_id"] = result["customer_id"].astype("Int64")
    result["monetary"] = result["monetary"].round(2)
    return result.sort_values(["segment", "monetary"], ascending=[True, False]).reset_index(drop=True)
