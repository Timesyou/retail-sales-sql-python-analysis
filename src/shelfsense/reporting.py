"""Write reproducible CSV, JSON and chart outputs from one pipeline run."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from .analytics import (
    build_kpis, country_performance, customer_rfm, monthly_sales, product_performance,
)


def create_outputs(
    frame: pd.DataFrame, audit: dict[str, int], output_dir: str | Path
) -> dict[str, object]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)

    kpis = build_kpis(frame)
    monthly = monthly_sales(frame)
    countries = country_performance(frame)
    products = product_performance(frame)
    rfm = customer_rfm(frame)

    monthly.to_csv(out / "monthly_sales.csv", index=False)
    countries.to_csv(out / "country_performance.csv", index=False)
    products.to_csv(out / "top_products.csv", index=False)
    rfm.to_csv(out / "customer_rfm.csv", index=False)
    quality_rows = [
        {"check": key, "rows": value}
        for key, value in audit.items()
        if key.endswith("_rows") or key == "exact_duplicate_rows_flagged"
    ]
    pd.DataFrame(quality_rows).to_csv(out / "data_quality.csv", index=False)

    report = {
        "kpis": kpis,
        "data_quality": audit,
        "methodology": {
            "revenue_definition": "quantity multiplied by unit price for rows classified as sale",
            "returns_and_cancellations": "retained in transaction_lines and excluded from gross sales KPIs",
            "missing_customer_id": "retained in sales KPIs; excluded only from customer RFM",
            "exact_duplicates": "flagged for review; never automatically deleted",
            "rfm_snapshot": "one day after the latest sale date in the processed data",
        },
    }
    (out / "summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")

    _save_bar(monthly, "month", "revenue", "Monthly sales revenue", out / "monthly_revenue.png")
    _save_bar(
        products.head(10).sort_values("revenue"), "description", "revenue",
        "Top products by sales revenue", out / "top_products.png", rotate=45,
    )
    _save_bar(
        countries.head(10).sort_values("revenue"), "country", "revenue",
        "Top countries by sales revenue", out / "country_revenue.png", rotate=35,
    )
    return report


def _save_bar(
    data: pd.DataFrame, x: str, y: str, title: str, path: Path, rotate: int = 0
) -> None:
    fig, axis = plt.subplots(figsize=(10, 5))
    if data.empty:
        axis.text(0.5, 0.5, "No eligible sales rows", ha="center", va="center")
        axis.set_axis_off()
    else:
        axis.bar(data[x].astype(str), data[y])
        axis.tick_params(axis="x", labelrotation=rotate)
        axis.set_ylabel("Revenue (GBP)")
    axis.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
