-- 01_overall_churn_and_kpis.sql
-- Purpose: Compute overall customer churn KPIs and monthly recurring revenue (MRR) exposure.
-- Demonstrates: SELECT, aggregate functions, CASE statements, JOINs.

SELECT
    COUNT(*) AS total_customers,
    SUM(CASE WHEN b.Churn = 'Yes' THEN 1 ELSE 0 END) AS churned_customers,
    SUM(CASE WHEN b.Churn = 'No' THEN 1 ELSE 0 END) AS retained_customers,
    ROUND(100.0 * SUM(CASE WHEN b.Churn = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(SUM(b.MonthlyCharges), 2) AS total_monthly_revenue,
    ROUND(SUM(CASE WHEN b.Churn = 'Yes' THEN b.MonthlyCharges ELSE 0 END), 2) AS churned_monthly_revenue,
    ROUND(
        100.0 * SUM(CASE WHEN b.Churn = 'Yes' THEN b.MonthlyCharges ELSE 0 END)
        / SUM(b.MonthlyCharges),
        2
    ) AS pct_monthly_revenue_lost,
    ROUND(AVG(c.tenure), 2) AS avg_tenure_months,
    ROUND(AVG(CASE WHEN b.Churn = 'Yes' THEN c.tenure END), 2) AS avg_tenure_churned,
    ROUND(AVG(CASE WHEN b.Churn = 'No' THEN c.tenure END), 2) AS avg_tenure_retained
FROM customers c
INNER JOIN billing_contracts b
    ON c.customer_id = b.customer_id;
