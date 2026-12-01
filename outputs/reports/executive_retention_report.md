# Executive Retention Insights Report

## 1. Executive Summary
Across **7,043** telecom customer accounts, **1,869** customers churned (**26.54%** overall churn rate). Because churned customers carry higher average monthly bills (**\$74.44** vs. **\$61.27** for retained customers), churn accounts for **\$139,130.85** in Monthly Recurring Revenue (MRR) out of **\$456,116.60** total MRR (**30.50%** of monthly revenue).

---

## 2. Strongest Churn Drivers (Verified from SQL & Python Analysis)

1. **Lack of Contract Commitment (`Month-to-month`):**
   - Month-to-month customers churn at **42.71%** (1,655 of 3,875 customers), compared to **11.27%** for One-year contracts and **2.83%** for Two-year contracts.
   - Month-to-month accounts represent **88.55%** of all churned customers (1,655 / 1,869) and **\$120,847.10** in churned MRR.
2. **Early-Lifecycle Vulnerability (`0–12 Months` Tenure):**
   - Median tenure for churned customers is **10.0 months** vs. **38.0 months** for retained customers.
   - Customers in their first **0–6 months** churn at **52.94%** (784 churned, **41.95%** of all churn), and **0–12 months** combined account for **1,037** churned customers (**55.48%** of all churn).
3. **Fiber Optic Service Without Support Add-Ons:**
   - Overall `Fiber optic` churn is **41.89%** vs. **18.96%** for `DSL` and **7.40%** for no internet service.
   - In the baseline Logistic Regression model, `InternetService_Fiber optic` has the largest positive log-odds coefficient (**+1.1807**, odds ratio **3.26**).
   - Fiber optic customers *without* `TechSupport` churn at **49.37%** (1,101 of 2,230), compared to **22.63%** for Fiber optic customers *with* `TechSupport`. Similarly, customers without `OnlineSecurity` churn at **41.77%** vs. **14.61%** with `OnlineSecurity`.
4. **Electronic Check Payment Method:**
   - `Electronic check` users churn at **45.29%** (1,071 of 2,365), nearly **3x** the rate of automatic payment methods (`Bank transfer (automatic)`: **16.71%**, `Credit card (automatic)`: **15.24%**).
5. **High-Risk Compound Segment (`New Fiber M2M <=12m`):**
   - SQL segmentation identifies **916** customers (**13.01%** of the base) on Month-to-month Fiber optic plans with `tenure <= 12` months. This single segment has a **70.20%** churn rate (643 churned), representing **34.40%** of all churned customers and **\$53,178.30** in churned MRR.

---

## 3. Baseline Predictive Model Performance
A leakage-free Logistic Regression pipeline (80/20 stratified split: 5,634 train / 1,409 test) was benchmarked against a Majority-Class Baseline (`DummyClassifier`):

| Model | Accuracy | Precision | Recall | Specificity | F1-Score | ROC-AUC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Majority Baseline (`DummyClassifier`) | 0.7346 | 0.0000 | 0.0000 | 1.0000 | 0.0000 | 0.5000 |
| Logistic Regression (threshold 0.50) | 0.8062 | 0.6593 | 0.5588 | 0.8957 | 0.6049 | 0.8422 |

- **Confusion Matrix (Test Set, N = 1,409):** TN = 927, FP = 108, FN = 165, TP = 209.
- **Practical Use:** With **0.8422 ROC-AUC**, the model ranks high-risk customers effectively for targeted outreach, though threshold tuning is recommended if recall (currently 55.88%) is prioritized over precision.

---

## 4. Actionable Retention Recommendations

1. **Launch a 90-Day Onboarding & Contract Migration Program for New Fiber M2M Customers**
   - **Target Segment:** `Month-to-month` + `Fiber optic` + `tenure <= 12 months` (**916** customers, **70.20%** churn, **\$53,178.30** churned MRR).
   - **Action:** Offer a structured step-up incentive (e.g., waived setup/equipment fee or modest monthly discount) to migrate from Month-to-month to a 1-year contract at month 3 or month 6, paired with proactive service quality check-ins during months 1–6.
   - **Why:** Moving customers past the 12-month mark and onto annual contracts addresses the two largest structural risk factors simultaneously.
2. **Bundle `TechSupport` and `OnlineSecurity` with Fiber Optic Plans**
   - **Target Segment:** **2,230** Fiber optic customers currently without `TechSupport` (**49.37%** churn rate; **1,101** churned).
   - **Action:** Include a 3-to-6-month complimentary trial of `TechSupport` and `OnlineSecurity` for new Fiber optic signups, or offer a discounted security/support bundle for existing Fiber M2M accounts.
   - **Why:** Fiber customers with `TechSupport` churn at **22.63%** vs. **49.37%** without it—a **26.74 percentage point** observed gap that warrants an A/B-tested bundle offer.
3. **Incentivize Migration from `Electronic check` to Autopay**
   - **Target Segment:** **2,365** `Electronic check` customers (**45.29%** churn rate; **1,071** churned).
   - **Action:** Offer a one-time bill credit or small recurring autopay discount for switching from `Electronic check` to `Bank transfer (automatic)` or `Credit card (automatic)`.
   - **Why:** Automatic payment methods exhibit **15.24%–16.71%** churn (and **43+ months** average tenure vs. **25.17 months** for electronic check). Note: an experiment is required to separate autopay friction reduction from customer self-selection.
4. **Deploy Score-Based Retention Outreach Using Tuned Probability Thresholds**
   - **Target Segment:** Existing `Month-to-month` customers with `tenure > 12` months (**1,881** customers, **33.55%** churn, **\$52,545.65** churned MRR) ranked by the Logistic Regression churn score.
   - **Action:** Lower the outreach threshold below 0.50 to increase recall on high-MRR accounts, and run a randomized holdout test to measure true incremental retention lift and ROI before scaling.
