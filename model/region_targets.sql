-- Region-level sales targets.
-- Extends the original monthly target table so Sales vs Target can be
-- reported by region as well as for the whole business.

CREATE TABLE fact_targets_region (
    target_month   DATE         NOT NULL,  -- first day of month
    region         VARCHAR(50)  NOT NULL,
    target_sales   DECIMAL(14,2) NOT NULL,
    PRIMARY KEY (target_month, region)
);

-- Reconciliation: region targets should add up to the company target.
-- SELECT target_month, SUM(target_sales) AS region_target_total
-- FROM fact_targets_region
-- GROUP BY target_month
-- ORDER BY target_month;
