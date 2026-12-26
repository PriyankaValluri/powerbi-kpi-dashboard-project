# KPI Definitions

One rule applies to every KPI below: **returned rows (`is_return = 1`) are excluded from sales, orders and margin**. They are only counted in the return rate. The DAX in `dax/measures.dax`, the SQL in `sql/source_views.sql` and the Python in `src/kpi_engine.py` all follow this.

Net sales for one row = `quantity × unit_price × (1 − discount_pct)`.
Cost for one row = `quantity × unit_cost`.

| KPI | Formula | Notes |
|---|---|---|
| Total Sales | SUM(net sales) over non-returned rows | Currency format in Power BI |
| Orders | COUNT of distinct `order_id`, non-returned rows | Distinct, because one order can have several lines |
| Average Order Value | Total Sales ÷ Orders | Blank/0 when there are no orders — use `DIVIDE` in DAX |
| Gross Margin % | (Total Sales − SUM(cost)) ÷ Total Sales | DAX returns a ratio (0.468); format as % in the model. Python returns 46.8 and names it `_pct` |
| YoY Growth % | (Sales this period − sales same period last year) ÷ sales same period last year | Needs marked date table; `SAMEPERIODLASTYEAR` |
| Sales MTD | Sales from the 1st of the selected month to the selected date | `TOTALMTD` |
| Sales YTD | Sales from Jan 1 of the selected year to the selected date | `TOTALYTD` |
| Return Rate % | Returned rows ÷ all rows | Row-based, because the sample data has one row per order line |
| Sales vs Target % | Actual sales ÷ target sales for the same period | Target table is monthly; period must match on both sides |
| Top Product | Product name with highest Total Sales in current filter context | `TOPN` + `MAXX`; ties return the first product found |

## Edge cases I decided on

- **No orders in selection**: AOV and margin show blank in Power BI (`DIVIDE` returns blank), 0.0 in Python. Blank is better on a dashboard than a fake zero.
- **Discount**: always applied before margin. Margin is on what the customer actually paid.
- **Returns**: a returned row never adds sales back. If a real system stored returns as negative quantity, I would change the rule and update all three implementations together.
- **Target period**: comparing YTD actual against a full-year target would look bad for the wrong reason, so the target measure sums only the months in the current filter context.
