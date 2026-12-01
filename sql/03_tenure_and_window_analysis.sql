-- 03_tenure_and_window_analysis.sql
-- Purpose: Tenure cohort churn analysis with cumulative share and ranking via Window Functions.
-- Demonstrates: CTEs, CASE, Window Functions (SUM() OVER, RANK() OVER).

WITH tenure_cohorts AS (
    SELECT
        c.customer_id,
        CASE
            WHEN c.tenure <= 6 THEN '01. 0-6 Months'
            WHEN c.tenure <= 12 THEN '02. 7-12 Months'
            WHEN c.tenure <= 24 THEN '03. 13-24 Months'
            WHEN c.tenure <= 48 THEN '04. 25-48 Months'
            ELSE '05. 49-72 Months'
        END AS tenure_band,
        b.MonthlyCharges,
        b.ChurnFlag
    FROM customers c
    INNER JOIN billing_contracts b
        ON c.customer_id = b.customer_id
),
cohort_summary AS (
    SELECT
        tenure_band,
        COUNT(*) AS customer_count,
        SUM(ChurnFlag) AS churned_count,
        ROUND(100.0 * SUM(ChurnFlag) / COUNT(*), 2) AS churn_rate_pct,
        ROUND(SUM(CASE WHEN ChurnFlag = 1 THEN MonthlyCharges ELSE 0 END), 2) AS churned_mrr
    FROM tenure_cohorts
    GROUP BY tenure_band
)
SELECT
    tenure_band,
    customer_count,
    churned_count,
    churn_rate_pct,
    ROUND(100.0 * churned_count / SUM(churned_count) OVER (), 2) AS share_of_total_churn_pct,
    SUM(churned_count) OVER (ORDER BY tenure_band) AS cumulative_churned_customers,
    churned_mrr,
    RANK() OVER (ORDER BY churn_rate_pct DESC) AS churn_risk_rank
FROM cohort_summary
ORDER BY tenure_band;
