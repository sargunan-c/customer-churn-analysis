# Customer Churn Analysis & Retention Insights

A complete, reproducible SQL + Python data analytics and baseline machine learning project analyzing telecom customer churn on the **IBM Telco Customer Churn** dataset (7,043 customer records).

## Key Findings
- **Overall Churn & Revenue Exposure:** **1,869 of 7,043** customers churned (**26.54%**), representing **\$139,130.85** in Monthly Recurring Revenue (MRR) out of **\$456,116.60** total MRR (**30.50%**).
- **Contract Type:** `Month-to-month` customers churn at **42.71%** (accounting for **88.55%** of all churned customers), compared to **11.27%** for `One year` and **2.83%** for `Two year` contracts.
- **Early Tenure Risk:** Churned customers have a median tenure of **10.0 months** vs. **38.0 months** for retained customers. Customers in the `0–6 Months` band churn at **52.94%** (**41.95%** of all churn).
- **Internet Service & Support:** `Fiber optic` customers churn at **41.89%** overall—rising to **49.37%** without `TechSupport` vs. **22.63%** with `TechSupport`.
- **Payment Method:** `Electronic check` users churn at **45.29%** vs. **15.24%–16.71%** for automatic bank/credit card payments.
- **Critical Compound Segment:** New (`<=12m`) `Month-to-month` `Fiber optic` customers (**916** accounts, **13.01%** of base) experience a **70.20%** churn rate and account for **34.40%** of all churn (**\$53,178.30** churned MRR).
- **Baseline Model:** A leakage-free Logistic Regression pipeline achieves **80.62% accuracy**, **0.6593 precision**, **0.5588 recall**, **0.6049 F1-score**, and **0.8422 ROC-AUC** on the stratified 20% test set (vs. 73.46% accuracy and 0.5000 ROC-AUC for the majority-class baseline).

---

## Project Structure

```text
customer-churn-analysis/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── Telco-Customer-Churn.csv          # Unmodified raw IBM dataset (7,043 rows)
│   └── processed/
│       ├── telco_churn_cleaned.csv           # Cleaned & validated dataset
│       └── telco_churn.db                    # Normalized 3-table SQLite database
├── sql/
│   ├── 01_overall_churn_and_kpis.sql
│   ├── 02_churn_by_contract_payment_charges.sql
│   ├── 03_tenure_and_window_analysis.sql
│   └── 04_customer_segmentation.sql
├── src/
│   ├── data_prep.py                          # Data cleaning, validation & SQLite builder
│   ├── run_sql_analysis.py                   # Executes SQL scripts & cross-validates vs. Pandas
│   ├── eda_analysis.py                       # Python EDA & Matplotlib/Seaborn chart generation
│   └── baseline_model.py                     # Leakage-free Logistic Regression baseline
├── models/
│   └── baseline_logistic_regression.joblib
├── outputs/
│   ├── charts/
│   │   ├── 01_overall_churn_and_mrr.png
│   │   ├── 02_churn_by_contract_and_payment.png
│   │   ├── 03_tenure_and_monthly_charges_distribution.png
│   │   ├── 04_internet_service_and_addons.png
│   │   ├── 05_customer_lifetime_and_revenue.png
│   │   └── 06_model_evaluation.png
│   └── reports/
│       ├── data_quality_summary.json
│       ├── sql_query_results.md
│       ├── sql_results.json
│       ├── eda_summary.json
│       ├── model_evaluation.json
│       └── executive_retention_report.md
└── documentation/
    ├── dataset_attribution.md
    └── methodology_and_limitations.md
```

---

## Setup & Execution

1. **Create and activate a virtual environment, then install dependencies:**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS/Linux:
   # source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Run the full reproducible pipeline:**
   ```bash
   python src/data_prep.py
   python src/run_sql_analysis.py
   python src/eda_analysis.py
   python src/baseline_model.py
   ```

---

## Dataset Attribution & License
- **Dataset:** IBM Telco Customer Churn (`Telco-Customer-Churn.csv`)
- **Source:** [IBM/telco-customer-churn-on-icp4d](https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv)
- **License:** Apache License 2.0 (see [documentation/dataset_attribution.md](documentation/dataset_attribution.md))

## Documentation & Reports
- [Executive Retention Insights Report](outputs/reports/executive_retention_report.md)
- [SQL Query Results](outputs/reports/sql_query_results.md)
- [Methodology, Assumptions & Limitations](documentation/methodology_and_limitations.md)
