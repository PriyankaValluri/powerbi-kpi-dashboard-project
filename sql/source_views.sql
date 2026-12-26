-- Source views if the data lives in a database instead of CSV files.
-- Power BI can connect to these views directly. The KPI rules match
-- docs/kpi_definitions.md: returns excluded from sales.

-- Clean sales lines with net sales and cost worked out once, here,
-- so every report uses the same formula.
CREATE VIEW vw_fact_sales AS
SELECT
    order_id,
    order_date,
    product_id,
    store_id,
    customer_id,
    quantity,
    unit_price,
    unit_cost,
    discount_pct,
    is_return,
    quantity * unit_price * (1 - discount_pct) AS net_sales,
    quantity * unit_cost AS total_cost
FROM fact_sales;

-- Monthly KPI summary. I use this to sanity-check the dashboard:
-- the Power BI monthly table should match this view.
-- Note: year_month formatting below is PostgreSQL style (TO_CHAR);
-- adjust for your database if needed.
CREATE VIEW vw_monthly_kpis AS
SELECT
    TO_CHAR(order_date, 'YYYY-MM') AS year_month,
    SUM(CASE WHEN is_return = 0 THEN net_sales ELSE 0 END) AS total_sales,
    COUNT(DISTINCT CASE WHEN is_return = 0 THEN order_id END) AS orders,
    SUM(CASE WHEN is_return = 0 THEN total_cost ELSE 0 END) AS total_cost,
    SUM(is_return) * 1.0 / COUNT(*) AS return_rate
FROM vw_fact_sales
GROUP BY TO_CHAR(order_date, 'YYYY-MM');

-- Actual vs target by month.
CREATE VIEW vw_sales_vs_target AS
SELECT
    k.year_month,
    k.total_sales,
    t.sales_target,
    k.total_sales / t.sales_target AS sales_vs_target_ratio
FROM vw_monthly_kpis k
JOIN fact_targets t ON t.year_month = k.year_month;
