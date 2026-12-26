# Model Relationships

How I set up the semantic model in Power BI Desktop, and why.

| From (one side) | To (many side) | Cardinality | Filter direction |
|---|---|---|---|
| `dim_date[date_key]` | `fact_sales[order_date]` | One-to-many | Single (dim → fact) |
| `dim_product[product_id]` | `fact_sales[product_id]` | One-to-many | Single |
| `dim_store[store_id]` | `fact_sales[store_id]` | One-to-many | Single |
| `dim_customer[customer_id]` | `fact_sales[customer_id]` | One-to-many | Single |
| `dim_date[year_month]` | `fact_targets[year_month]` | One-to-many | Single |

## Notes from building it

- **Single direction everywhere.** Bidirectional filtering can create ambiguous paths and surprising numbers. With a star schema I do not need it.
- **Mark `dim_date` as the date table** (Table tools → Mark as date table, date column `date_key`). Without this, `SAMEPERIODLASTYEAR`, `TOTALMTD` and `TOTALYTD` gave me blanks or wrong results. The date table must have continuous dates with no gaps — the `CALENDAR` example in `dax/measures.dax` guarantees that.
- **Hide the key columns** in report view (`product_id`, `store_id`, `customer_id` on the fact) so the field list stays clean. Keep the descriptive columns visible.
- **Targets join through `year_month`.** The target table is monthly, so it connects to the date dimension at month grain, not to individual sales rows. That keeps Sales vs Target honest at month, quarter and year level.
- **Sort month_name by month number** (Sort by column), otherwise April comes before January in every chart. I learned this the annoying way.
- Measures live in a dedicated `_Measures` table so they are easy to find.
