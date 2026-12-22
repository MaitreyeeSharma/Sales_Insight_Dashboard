# Sales Intelligence Dashboard

## Problem

Sales can grow while profit falls. Regional managers need to separate changes in revenue from changes in margin before choosing where to investigate.

```mermaid
flowchart LR
    N0["Order lines"] --> N1["Python metrics"] --> N2["Panel dashboard"]
```

## Profit variance bridge

Compare two periods in one currency. Revenue effect uses prior margin. Margin effect uses current revenue. Zero prior revenue leaves the split undefined.

![Profit variance bridge running locally with fictional input](review/preview.png)

Download the repository and open [review/index.html](review/index.html) locally. Expand **Edit input records**, change the example JSON and select **Apply changes**. Filter the table to export just the visible rows. This standalone tool processes up to 500 records in memory and has no live connection to the main application.

Run `node review/analysis.test.cjs` from the repository root to check the calculations and input validation with Node.js 22.

## Project overview

A business analytics portfolio project for measuring order performance across years, regions and product categories. The original Tableau workbook is retained alongside a new Python-based application.

## Features
- Revenue, profit, distinct orders, units sold and weighted profit margin.
- Interactive year, region and category filters.
- Monthly trends, regional/category/state/segment breakdowns and annual revenue comparisons.
- Downloadable Excel reports reflecting the selected filters.
- Separate data validation, KPI calculations and presentation modules.

## Dashboard preview

![Actual running dashboard on demo data](docs/dashboard.png)

## Run locally

Python 3.11+ is recommended.

```bash
python -m venv .venv
# Activate the environment, then:
python -m pip install -r requirements.txt
panel serve app.py --show
```

The application locates the order-data worksheet in the included `Sales Data.xls`. It does not need a Tableau installation. The original Tableau workbook may require reconnecting its local source references, including an external hex-map workbook that is not included.

## Structure

| Path | Purpose |
|---|---|
| `app.py` | Panel dashboard and Excel report export |
| `sales_analytics/data.py` | Workbook ingestion and schema validation |
| `sales_analytics/metrics.py` | Reusable filtering, aggregation and KPI functions |
| `tests/` | Calculation and validation tests |
| `sales_analysis.twb` | Original Tableau workbook |
| `Sales Data.xls` | Existing order-line dataset |

## Metrics

Revenue and profit are sums of source order-line values. Orders are distinct order identifiers rather than row counts. Margin is total profit divided by total revenue (undefined when revenue is zero). Annual growth compares consecutive calendar years present in the filtered selection; missing prior years and zero prior revenue return no growth value. Partial periods are not automatically annualized. Amounts are in source currency.

## Tests

```bash
python -m unittest discover -s tests -v
```

This is a portfolio demonstration, not a deployed client engagement. Dataset provenance and redistribution rights should be confirmed before reusing or distributing the workbook. No business uplift is claimed.

The repository workbook was validated against the Python loader: 10,194 order lines and 5,111 distinct orders. Nine calculation/validation tests cover aggregation, weighted margin, filters, missing fields, invalid values, duplicate row IDs and year-over-year comparison.
