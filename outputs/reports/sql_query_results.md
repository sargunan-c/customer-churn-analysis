# SQL Analysis Query Results

## 01_overall_churn_and_kpis.sql

### Query 1

| total_customers | churned_customers | retained_customers | churn_rate_pct | total_monthly_revenue | churned_monthly_revenue | pct_monthly_revenue_lost | avg_tenure_months | avg_tenure_churned | avg_tenure_retained |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7043 | 1869 | 5174 | 26.54 | 456116.6 | 139130.85 | 30.5 | 32.37 | 17.98 | 37.57 |


## 02_churn_by_contract_payment_charges.sql

### Query 1

| Contract | customer_count | churned_count | churn_rate_pct | avg_monthly_charges | monthly_revenue_lost |
| --- | --- | --- | --- | --- | --- |
| Month-to-month | 3875 | 1655 | 42.71 | 66.4 | 120847.1 |
| One year | 1473 | 166 | 11.27 | 65.05 | 14118.45 |
| Two year | 1695 | 48 | 2.83 | 60.77 | 4165.3 |


### Query 2

| PaymentMethod | customer_count | churned_count | churn_rate_pct | avg_tenure_months |
| --- | --- | --- | --- | --- |
| Electronic check | 2365 | 1071 | 45.29 | 25.17 |
| Mailed check | 1612 | 308 | 19.11 | 21.83 |
| Bank transfer (automatic) | 1544 | 258 | 16.71 | 43.66 |
| Credit card (automatic) | 1522 | 232 | 15.24 | 43.27 |


### Query 3

| charge_tier | customer_count | churned_count | churn_rate_pct | avg_monthly_charges |
| --- | --- | --- | --- | --- |
| 1. Low (<$35) | 1731 | 188 | 10.86 | 22.0 |
| 2. Medium ($35-$69.99) | 1721 | 407 | 23.65 | 54.72 |
| 3. High ($70-$94.99) | 2283 | 852 | 37.32 | 82.38 |
| 4. Very High ($95+) | 1308 | 422 | 32.26 | 103.81 |


### Query 4

| InternetService | TechSupport | customer_count | churned_count | churn_rate_pct |
| --- | --- | --- | --- | --- |
| DSL | No | 1243 | 345 | 27.76 |
| DSL | Yes | 1178 | 114 | 9.68 |
| Fiber optic | No | 2230 | 1101 | 49.37 |
| Fiber optic | Yes | 866 | 196 | 22.63 |
| No | No internet service | 1526 | 113 | 7.4 |


## 03_tenure_and_window_analysis.sql

### Query 1

| tenure_band | customer_count | churned_count | churn_rate_pct | share_of_total_churn_pct | cumulative_churned_customers | churned_mrr | churn_risk_rank |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01. 0-6 Months | 1481 | 784 | 52.94 | 41.95 | 784 | 49896.1 | 1 |
| 02. 7-12 Months | 705 | 253 | 35.89 | 13.54 | 1037 | 19058.15 | 2 |
| 03. 13-24 Months | 1024 | 294 | 28.71 | 15.73 | 1331 | 23081.65 | 3 |
| 04. 25-48 Months | 1594 | 325 | 20.39 | 17.39 | 1656 | 27462.5 | 4 |
| 05. 49-72 Months | 2239 | 213 | 9.51 | 11.4 | 1869 | 19632.45 | 5 |


## 04_customer_segmentation.sql

### Query 1

| risk_segment | customer_count | pct_of_base | churned_count | churn_rate_pct | pct_of_all_churn | avg_monthly_charges | total_mrr | churned_mrr | risk_rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Critical Risk: New Fiber M2M (<=12m) | 916 | 13.01 | 643 | 70.2 | 34.4 | 82.08 | 75183.15 | 53178.3 | 1 |
| High Risk: New Non-Fiber M2M (<=12m) | 1078 | 15.31 | 381 | 35.34 | 20.39 | 37.94 | 40903.35 | 15123.15 | 2 |
| Elevated Risk: Tenured M2M (>12m) | 1881 | 26.71 | 631 | 33.55 | 33.76 | 75.07 | 141207.65 | 52545.65 | 3 |
| Low Risk: Loyal Long-Term Contract | 2689 | 38.18 | 185 | 6.88 | 9.9 | 67.14 | 180530.5 | 16529.6 | 4 |
| Moderate/Low Risk: Early Contract | 479 | 6.8 | 29 | 6.05 | 1.55 | 38.19 | 18291.95 | 1754.15 | 5 |

