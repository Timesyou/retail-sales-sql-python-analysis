# ShelfSense — Retail Analytics Workbench

**An end-to-end, auditable retail analytics project using Python, pandas, SQLite, SQL and Streamlit.**

ShelfSense takes transaction-level retail data, standardises the source schema, classifies sales/returns/cancellations/invalid rows, writes an analytical SQLite warehouse, and exports business tables and charts. The optional dashboard reads the generated warehouse locally.

This project uses the public **UCI Online Retail** dataset for the full analysis. The source describes 541,909 transaction rows for a UK-based online retailer, covering 1 December 2010 to 9 December 2011. The source workbook is not committed; the download script fetches it from UCI. The tiny CSV under tests/fixtures is a hand-authored software-test fixture only, not source data and not evidence for business findings.

## Questions this project answers

- How much gross sales revenue was recorded, and how did it change month to month?
- Which countries and products contributed the most revenue?
- How many invoices, units and identified customers appear in the processed sales rows?
- What does a transparent Recency/Frequency/Monetary (RFM) customer view show?
- How many rows are sales, returns, cancellations, invalid records, or exact duplicates flagged for review?

## Data-quality policy

| Situation | Treatment |
|---|---|
| Positive quantity and positive unit price | Included as a sale |
| Invoice number begins with C | Classified as cancellation; retained for audit |
| Negative quantity without a cancellation invoice | Classified as return; retained for audit |
| Zero quantity, non-positive price or missing core transaction fields | Classified as invalid; retained for audit |
| Missing customer ID | Retained in sales reporting; excluded only from customer-level RFM |
| Exact duplicate row | Flagged, not silently deleted |

Gross sales revenue is the sum of quantity multiplied by unit price for rows classified as sales. This is a deliberately explicit metric definition; it is not net revenue after refunds, tax, shipping or other accounting adjustments. The RFM snapshot date is one day after the latest eligible sale date in the processed data. RFM segment names are relative rank-based groupings, not a predictive model or a promise of future customer behaviour.

## Quick start

Python 3.10 or newer is required.

~~~bash
git clone https://github.com/Timesyou/retail-sales-sql-python-analysis.git
cd retail-sales-sql-python-analysis
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[test,dashboard]"
python scripts/download_uci_dataset.py
python -m shelfsense --input "data/raw/Online Retail.xlsx"
python -m pytest
~~~

The pipeline creates a local SQLite database plus reports:

~~~text
data/processed/shelfsense.sqlite
reports/summary.json
reports/data_quality.csv
reports/monthly_sales.csv
reports/country_performance.csv
reports/top_products.csv
reports/customer_rfm.csv
reports/monthly_revenue.png
reports/top_products.png
reports/country_revenue.png
~~~

Launch the optional dashboard after the pipeline finishes:

~~~bash
streamlit run dashboard.py
~~~

To process another compatible CSV or Excel workbook, pass its path with --input:

~~~bash
python -m shelfsense --input path/to/transactions.xlsx \
  --database data/processed/analysis.sqlite --output-dir reports
~~~

## SQL exploration

The pipeline creates analyst-friendly SQLite tables: transaction_lines, sales_lines, monthly_sales, country_performance, product_performance, customer_rfm, and run_metadata.

Open sql/analysis_queries.sql in a SQLite client and run the queries against data/processed/shelfsense.sqlite. The queries cover commercial KPIs, month trends, markets, products, customer segments and data-quality disposition.

## Tests and reproducibility

The test suite uses a small, explicitly labelled fixture to check schema normalisation, sale/return/cancellation classification, KPI arithmetic, RFM output, CSV/JSON/chart generation, duplicate handling, Excel ingestion and SQLite persistence. Tests do not assert findings for the full UCI dataset. A GitHub Actions workflow runs the same tests on pushes and pull requests.

Every pipeline run records the input filename, byte size, SHA-256 checksum, UTC run time and pandas version in the JSON summary and SQLite run_metadata table. This makes the exact input file used for an analysis identifiable.

## Project structure

~~~text
src/shelfsense/       ingest, schema, cleaning, analytics, reporting, warehouse, CLI
sql/                  reusable analyst queries
scripts/              official dataset download helper
tests/fixtures/       small hand-authored test input
dashboard.py          optional local Streamlit dashboard
data/                 local source and processed data (not committed)
reports/              generated analysis outputs (not committed)
~~~

## Dataset attribution

Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33. The dataset is licensed under Creative Commons Attribution 4.0 International (CC BY 4.0). Retain this attribution when reusing or adapting the dataset.

## Limitations

- The dataset is historical and describes one retailer; findings do not establish current retail-market behaviour.
- Gross sales excludes returns and cancellations rather than attempting a full accounting reconciliation.
- Customer RFM requires an identified customer ID and is descriptive, not predictive.
- The full source workbook must be downloaded separately; no real-world findings are claimed from the test fixture.
