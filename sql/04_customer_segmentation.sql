-- 04_customer_segmentation.sql
-- Purpose: Segment customers into actionable retention risk tiers and quantify MRR exposure.
-- Demonstrates: Multi-table JOINs, CTEs, CASE segmentation, Window Functions.

WITH customer_features AS (
    SELECT
        c.customer_id,
        c.tenure,
        c.SeniorCitizen,
        s.InternetService,
        s.OnlineSecurity,
        s.TechSupport,
        s.AddonServiceCount,
        b.Contract,
        b.PaymentMethod,
        b.PaperlessBilling,
        b.MonthlyCharges,
        b.TotalCharges,
        b.ChurnFlag
    FROM customers c
    INNER JOIN services s
        ON c.customer_id = s.customer_id
    INNER JOIN billing_contracts b
        ON c.customer_id = b.customer_id
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN Contract = 'Month-to-month' AND tenure <= 12 AND InternetService = 'Fiber optic'
                THEN 'Critical Risk: New Fiber M2M (<=12m)'
            WHEN Contract = 'Month-to-month' AND tenure <= 12
                THEN 'High Risk: New Non-Fiber M2M (<=12m)'
            WHEN Contract = 'Month-to-month' AND tenure > 12
                THEN 'Elevated Risk: Tenured M2M (>12m)'
            WHEN Contract IN ('One year', 'Two year') AND tenure <= 24
                THEN 'Moderate/Low Risk: Early Contract'
            ELSE 'Low Risk: Loyal Long-Term Contract'
        END AS risk_segment
    FROM customer_features
),
segment_metrics AS (
    SELECT
        risk_segment,
        COUNT(*) AS customer_count,
        SUM(ChurnFlag) AS churned_count,
        ROUND(100.0 * SUM(ChurnFlag) / COUNT(*), 2) AS churn_rate_pct,
        ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges,
        ROUND(SUM(MonthlyCharges), 2) AS total_mrr,
        ROUND(SUM(CASE WHEN ChurnFlag = 1 THEN MonthlyCharges ELSE 0 END), 2) AS churned_mrr
    FROM segmented
    GROUP BY risk_segment
)
SELECT
    risk_segment,
    customer_count,
    ROUND(100.0 * customer_count / SUM(customer_count) OVER (), 2) AS pct_of_base,
    churned_count,
    churn_rate_pct,
    ROUND(100.0 * churned_count / SUM(churned_count) OVER (), 2) AS pct_of_all_churn,
    avg_monthly_charges,
    total_mrr,
    churned_mrr,
    RANK() OVER (ORDER BY churn_rate_pct DESC) AS risk_rank
FROM segment_metrics
ORDER BY churn_rate_pct DESC;
