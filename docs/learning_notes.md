# Learning Notes — Power BI KPI Dashboard

I am learning data engineering and analytics by building small projects on my own, with AI help for code and structure. These notes are what I actually learned from this one, written so I can explain it in an interview without bluffing.

## What I was trying to learn

- How to model data for Power BI: fact table in the middle, dimensions around it, one-to-many relationships.
- How to write DAX measures for real KPIs — sales, AOV, margin, YoY, MTD/YTD, return rate, sales vs target.
- Why a marked date table matters for time intelligence.
- How to design dashboard pages around questions, not around chart types.
- How to verify dashboard numbers with Python so I trust them.

## Key ideas I can now explain

- **Star schema**: `fact_sales` holds the numbers (quantity, price, cost, discount). `dim_date`, `dim_product`, `dim_store`, `dim_customer` hold the descriptions. Filters flow from dimensions into the fact.
- **Measure vs calculated column**: a measure is calculated at query time and respects slicers. A calculated column is stored row by row. KPIs belong in measures.
- **Filter context**: a DAX measure answers "sales for whatever the user has selected right now." `CALCULATE` changes that selection, which is how YoY and MTD work.
- **Marked date table**: a continuous date table, marked as the date table, is what makes `SAMEPERIODLASTYEAR`, `TOTALMTD` and `TOTALYTD` behave.
- **One definition, everywhere**: returns excluded from sales in DAX, SQL and Python. If the rule lives in three places, all three must match, so I wrote it down in `docs/kpi_definitions.md`.

## Problems I faced

- YoY blank until I marked the date table.
- AOV wrong when dividing by rows instead of distinct orders.
- Margin % showing 0.468 instead of 46.8% — a formatting fix, not a formula fix.
- Target comparison needed a target table joined by month; a single yearly number was not enough for the monthly visual.

## What I would do differently next time

- Write KPI definitions before touching Power BI.
- Build the date table first, before any measure.
- Check each measure against a hand calculation on a tiny slice of data before building visuals on top of it.
