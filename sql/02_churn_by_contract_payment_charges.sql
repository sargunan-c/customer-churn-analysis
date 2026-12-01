-- 02_churn_by_contract_payment_charges.sql
-- Purpose: Analyze churn across Contract, PaymentMethod, MonthlyCharges tiers, and InternetService.
-- Demonstrates: JOINs, WHERE, GROUP BY, CASE statements, CTEs.

-- Query 1: Churn by Contract Type
SELECT
    b.Contract,
    COUNT(*) AS customer_count,
    SUM(b.ChurnFlag) AS churned_count,
    ROUND(100.0 * SUM(b.ChurnFlag) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(AVG(b.MonthlyCharges), 2) AS avg_monthly_charges,
    ROUND(SUM(CASE WHEN b.ChurnFlag = 1 THEN b.MonthlyCharges ELSE 0 END), 2) AS monthly_revenue_lost
FROM billing_contracts b
GROUP BY b.Contract
ORDER BY churn_rate_pct DESC;

-- Query 2: Churn by Payment Method
SELECT
    b.PaymentMethod,
    COUNT(*) AS customer_count,
    SUM(b.ChurnFlag) AS churned_count,
    ROUND(100.0 * SUM(b.ChurnFlag) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(AVG(c.tenure), 2) AS avg_tenure_months
FROM billing_contracts b
INNER JOIN customers c
    ON b.customer_id = c.customer_id
GROUP BY b.PaymentMethod
ORDER BY churn_rate_pct DESC;

-- Query 3: Churn by Monthly Charges Tier (computed via CASE)
WITH charge_tiers AS (
    SELECT
        b.customer_id,
        b.MonthlyCharges,
        b.ChurnFlag,
        CASE
            WHEN b.MonthlyCharges < 35.0 THEN '1. Low (<$35)'
            WHEN b.MonthlyCharges < 70.0 THEN '2. Medium ($35-$69.99)'
            WHEN b.MonthlyCharges < 95.0 THEN '3. High ($70-$94.99)'
            ELSE '4. Very High ($95+)'
        END AS charge_tier
    FROM billing_contracts b
    WHERE b.MonthlyCharges > 0
)
SELECT
    charge_tier,
    COUNT(*) AS customer_count,
    SUM(ChurnFlag) AS churned_count,
    ROUND(100.0 * SUM(ChurnFlag) / COUNT(*), 2) AS churn_rate_pct,
    ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges
FROM charge_tiers
GROUP BY charge_tier
ORDER BY charge_tier;

-- Query 4: Churn by Internet Service & Tech Support
SELECT
    s.InternetService,
    s.TechSupport,
    COUNT(*) AS customer_count,
    SUM(b.ChurnFlag) AS churned_count,
    ROUND(100.0 * SUM(b.ChurnFlag) / COUNT(*), 2) AS churn_rate_pct
FROM services s
INNER JOIN billing_contracts b
    ON s.customer_id = b.customer_id
GROUP BY s.InternetService, s.TechSupport
ORDER BY s.InternetService, churn_rate_pct DESC;
