# Power BI KPI Dashboard Project

I built this project while learning Power BI properly — not just dragging charts onto a page, but modeling the data first, writing DAX measures I can explain, and checking the numbers outside Power BI so I know they are right. I used AI help for structure and code while learning, and I wrote down what I learned in [docs/learning_notes.md](docs/learning_notes.md).

The data is synthetic retail sales data (2024–2025). There is no fake dashboard file in this repo — instead I documented the model, the DAX, and the page design in enough detail that I (or anyone) can rebuild the exact dashboard in Power BI Desktop, step by step, from the sample data.

## Questions this dashboard answers

- How much did we sell, and is it growing compared to last year?
- What is the average order value, and is margin healthy?
- Which products and categories bring in the most sales?
- Which stores and regions perform best?
- Are we hitting the monthly sales target?
- How many orders come back as returns?

## Dashboard pages

| Page | What it shows |
|---|---|
| Executive Overview | KPI cards (Total Sales, Orders, AOV, Gross Margin %, YoY Growth, Sales vs Target), monthly sales trend, sales by category |
| Sales Performance | MTD / YTD sales, YoY comparison by month, target vs actual, return rate trend |
| Product & Category | Top products, category and subcategory breakdown, margin by category |
| Store Operations | Sales and orders by store and region, AOV by store, returns by store |

Visual-by-visual layout, slicers, drill-through and row-level security ideas are in [docs/dashboard_design.md](docs/dashboard_design.md).

## How the data flows

```mermaid
flowchart LR
    A[sample_data CSV files<br/>sales, products, stores, targets] --> B[Power Query cleaning<br/>sql/power_query.m]
    B --> C[Star schema<br/>fact_sales + dim_date<br/>dim_product, dim_store, dim_customer]
    C --> D[Semantic model<br/>relationships, marked date table]
    D --> E[DAX measures<br/>dax/measures.dax]
    E --> F[Dashboard pages<br/>cards, trends, drill-through]
    A --> G[Python KPI engine<br/>src/kpi_engine.py]
    G --> H[Number check<br/>same KPIs, no Power BI needed]
```

The Python engine is my safety net: if a DAX measure and the Python result disagree, one of them is wrong and I go find out why.

## KPI definitions (short version)

Full definitions, formulas and edge cases are in [docs/kpi_definitions.md](docs/kpi_definitions.md).

| KPI | Definition |
|---|---|
| Total Sales | Sum of quantity × unit price × (1 − discount), returned rows excluded |
| Orders | Distinct order count, returned rows excluded |
| Average Order Value | Total Sales ÷ Orders |
| Gross Margin % | (Total Sales − total cost) ÷ Total Sales |
| YoY Growth % | (This year sales − last year sales) ÷ last year sales |
| Sales MTD / YTD | Sales from month start / year start up to the selected date |
| Return Rate % | Returned rows ÷ all rows |
| Sales vs Target % | Actual sales ÷ target sales for the period |
| Top Product | Product with the highest Total Sales |

## Sample KPI output

From `python3 src/kpi_engine.py` on the sample data in this repo:

```text
total_sales: 78282.32
total_orders: 683
average_order_value: 114.62
gross_margin_pct: 46.8
return_rate_pct: 3.53
sales_2024: 31428.4
sales_2025: 46853.91
yoy_growth_2025_pct: 49.08
sales_mtd_dec_2025: 5602.03
top_product: Smart Watch
top_product_sales: 21501.07
sales_vs_target_2025_pct: 102.08
sales_by_category: Electronics 29660.05, Apparel 20749.79, Home 20296.99, Fitness 7575.49
```

These are the numbers the Power BI cards should show when the dashboard is rebuilt from the same files. The growth looks high because I generated the sample data with growth built in — it is practice data, not a real business result.

## How to rebuild it in Power BI Desktop

1. Get Data → Text/CSV, load `sample_data/sales.csv`, `products.csv`, `stores.csv`, `targets.csv`. Or paste the cleaning steps from [sql/power_query.m](sql/power_query.m) into the Advanced Editor.
2. In Power Query, check types: dates as Date, quantity as Whole Number, prices and discount as Decimal Number. The M script already does this.
3. Create a date table (DAX `CALENDAR` example is at the top of [dax/measures.dax](dax/measures.dax)) and mark it as the date table. Time intelligence measures need this.
4. Build the star schema relationships from [model/relationships.md](model/relationships.md): one-to-many from each dimension to `fact_sales`, single direction.
5. Add the measures from [dax/measures.dax](dax/measures.dax) one by one. Format money as currency, percentages as %.
6. Build the four pages following [docs/dashboard_design.md](docs/dashboard_design.md). Start with the Executive Overview cards and check them against the sample output above.
7. Add slicers for Year, Category and Region. Set up drill-through from Product to a product detail page.
8. Optional: add the row-level security role described in the design doc so a store manager only sees their region.

If the source data lives in SQL instead of CSV, [model/star_schema.sql](model/star_schema.sql) has the table DDL and [sql/source_views.sql](sql/source_views.sql) has the views I would point Power BI at.

## Repo structure

```text
.
├── README.md
├── docs/
│   ├── learning_notes.md       what I learned, in my own words
│   ├── kpi_definitions.md      exact KPI formulas and edge cases
│   └── dashboard_design.md     page and visual layout, slicers, RLS
├── model/
│   ├── star_schema.sql         fact and dimension DDL
│   └── relationships.md        cardinality and filter direction notes
├── dax/
│   └── measures.dax            commented DAX measures
├── sql/
│   ├── source_views.sql        SQL views for a database source
│   └── power_query.m           Power Query cleaning steps
├── src/
│   └── kpi_engine.py           Python check of every KPI
├── sample_data/                synthetic sales, products, stores, targets
└── tests/
    └── test_kpi_engine.py      unit tests for the KPI math
```

## Problems I faced

- My first YoY measure returned blank. The reason: I had not marked a date table, so `SAMEPERIODLASTYEAR` had nothing reliable to work with. Marking the date table fixed it.
- Returns quietly inflated my sales at first. I decided on one rule — returned rows never count as sales — and applied it in DAX, SQL and Python the same way.
- AOV looked wrong when I divided by row count instead of distinct orders. One order can have more than one line, so `DISTINCTCOUNT` matters.
- Percentages formatted as decimals (0.468 instead of 46.8%) confused me until I set the measure format instead of multiplying by 100 in DAX. In Python I keep percent as a number like 46.8 and say so in the name (`_pct`).

## What I learned

- Model first, visuals second. A clean star schema makes DAX short and correct; a messy flat table makes every measure a fight.
- Measures, not calculated columns, for anything that should respond to slicers.
- Time intelligence only works well with a proper marked date table that has no gaps.
- Writing the KPI definition in plain words before writing DAX saves a lot of rework.
- Checking numbers with a second tool (Python here) catches mistakes that looking at the dashboard never will.

## What I want to improve next

- Rebuild it in Power BI Desktop and add screenshots of the four pages.
- Add a proper target table by month and region so Sales vs Target works at region level too.
- Try calculation groups for MTD/QTD/YTD instead of separate measures.
- Publish to the Power BI service with scheduled refresh and row-level security turned on.

## Run the number check

```bash
python3 src/kpi_engine.py
python3 -m unittest discover -s tests -v
```

No extra packages needed; it uses only the Python standard library.
