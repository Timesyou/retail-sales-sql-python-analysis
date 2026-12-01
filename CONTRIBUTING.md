# Working on ShelfSense

1. Create a virtual environment and install the package with its test extra.
2. Make one focused change at a time.
3. Add or update a test for every change to cleaning rules, KPI definitions, or output schemas.
4. Run the pytest suite before opening a pull request.
5. Do not commit the original workbook, generated customer-level extracts, API keys, or personal data.
6. When changing a metric definition, update the README, SQL comments and methodology metadata together.

Keep findings traceable to the input file and documented metric definitions. Do not use test-fixture outputs as evidence about the UCI retailer.
