-- Star schema for the Power BI KPI dashboard.
-- I load these tables (or the CSVs in sample_data) into Power BI and
-- build one-to-many relationships from each dimension to fact_sales.
-- Written in standard SQL so it works with small changes in most databases.

CREATE TABLE dim_date (
    date_key      DATE PRIMARY KEY,
    year          INT  NOT NULL,
    quarter       INT  NOT NULL,
    month         INT  NOT NULL,
    month_name    VARCHAR(20) NOT NULL,
    year_month    VARCHAR(7)  NOT NULL,   -- '2025-01', joins to targets
    day_of_week   VARCHAR(20) NOT NULL,
    is_weekend    BOOLEAN NOT NULL
);

CREATE TABLE dim_product (
    product_id    VARCHAR(20) PRIMARY KEY,
    product_name  VARCHAR(100) NOT NULL,
    category      VARCHAR(50)  NOT NULL,
    subcategory   VARCHAR(50)  NOT NULL,
    list_price    DECIMAL(10,2) NOT NULL,
    unit_cost     DECIMAL(10,2) NOT NULL
);

CREATE TABLE dim_store (
    store_id      VARCHAR(20) PRIMARY KEY,
    store_name    VARCHAR(100) NOT NULL,
    region        VARCHAR(50)  NOT NULL
);

CREATE TABLE dim_customer (
    customer_id   VARCHAR(20) PRIMARY KEY,
    customer_segment VARCHAR(50)
);

CREATE TABLE fact_sales (
    order_id      VARCHAR(20) NOT NULL,
    order_date    DATE NOT NULL REFERENCES dim_date (date_key),
    product_id    VARCHAR(20) NOT NULL REFERENCES dim_product (product_id),
    store_id      VARCHAR(20) NOT NULL REFERENCES dim_store (store_id),
    customer_id   VARCHAR(20) NOT NULL REFERENCES dim_customer (customer_id),
    quantity      INT NOT NULL,
    unit_price    DECIMAL(10,2) NOT NULL,
    unit_cost     DECIMAL(10,2) NOT NULL,
    discount_pct  DECIMAL(5,4) NOT NULL DEFAULT 0,
    is_return     INT NOT NULL DEFAULT 0   -- 1 = returned, excluded from sales KPIs
);

-- Monthly sales targets. Kept separate from fact_sales because a target
-- is a plan number, not a transaction.
CREATE TABLE fact_targets (
    year_month    VARCHAR(7) PRIMARY KEY,  -- '2025-01'
    sales_target  DECIMAL(12,2) NOT NULL
);
