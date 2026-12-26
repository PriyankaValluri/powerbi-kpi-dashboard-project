# Dashboard Design

I designed the pages around the questions a sales manager would ask, in the order they would ask them: "How are we doing?" first, details after.

## Page 1 — Executive Overview

- Top row, KPI cards: Total Sales, Orders, Average Order Value, Gross Margin %, YoY Growth %, Sales vs Target %.
- Line chart: Total Sales by month, with last year as a second line (YoY visual).
- Bar chart: Total Sales by category.
- Slicers: Year, Category, Region. Year defaults to the latest year.

## Page 2 — Sales Performance

- Cards: Sales MTD, Sales YTD, Return Rate %.
- Column + line combo: monthly actual sales (columns) vs monthly target (line).
- Table: month, sales, sales same month last year, YoY Growth %.
- Line chart: Return Rate % by month, so a returns problem is visible early.

## Page 3 — Product & Category

- Bar chart: Top 10 products by Total Sales (Top N filter on the visual).
- Matrix: category → subcategory, with Total Sales, Gross Margin % and Orders.
- Card: Top Product name and its sales.
- Drill-through: right-click a product → Product Detail page (monthly trend, margin, return rate for that product only). Drill-through filter field: `dim_product[product_name]`.

## Page 4 — Store Operations

- Bar chart: Total Sales by store.
- Table: store, region, orders, AOV, return rate.
- Map or filled map by region if location data is added later; the sample data only has region names, so a bar chart is more honest for now.

## Design choices

- Same slicer position on every page, synced slicers for Year/Category/Region so selections carry across pages.
- Currency measures formatted with 0 decimals on cards, 2 decimals in tables.
- Percentages formatted in the model, never multiplied by 100 inside DAX.
- One accent color for actuals, grey for last year/target, so comparisons read instantly.
- Page titles are questions ("Are we hitting target?") where it helps, plain names where it does not.

## Row-level security idea

Create a role `Region Manager` with a DAX filter on `dim_store`:

```dax
[region] = USERPRINCIPALNAME()
```

In a real setup that would map to a user-to-region table instead of comparing to the login name directly. I kept it as a documented idea here because the sample data has no real users; turning RLS on happens in the Power BI service after publishing.
