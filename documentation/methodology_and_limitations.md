# Methodology, Assumptions, and Limitations

## 1. Data Preparation & Cleaning Decisions
- **Raw Data Preservation:** `data/raw/Telco-Customer-Churn.csv` is never modified. All transformations are written to `data/processed/telco_churn_cleaned.csv` and `data/processed/telco_churn.db`.
- **Blank `TotalCharges` Handling (11 rows):** In the raw file, `TotalCharges` was typed as a string because 11 records contained whitespace (`" "`). Inspection confirmed all 11 records have `tenure == 0` and `Churn == "No"` (newly onboarded customers not yet billed a full cycle). These values were imputed to `0.0` rather than dropping valid customer records.
- **Duplicates & Target Validation:** 0 exact duplicate rows and 0 duplicate `customerID` values were found across all 7,043 rows. `Churn` contains only `Yes` (1,869) and `No` (5,174).
- **Database Normalization:** For SQL analysis, the cleaned dataset was loaded into a 3-table SQLite database (`customers`, `services`, `billing_contracts`) indexed on `customer_id`.

## 2. Modeling Methodology & Leakage Prevention
- **Train/Test Split:** Stratified 80/20 split (`5,634` train, `1,409` test; `random_state=42`) preserving the 26.54% churn rate in both sets.
- **Leakage Prevention:** `StandardScaler` (for numeric features) and `OneHotEncoder(drop="first", handle_unknown="ignore")` (for categorical features) are encapsulated inside a `scikit-learn` `Pipeline` + `ColumnTransformer` fitted exclusively on the training set.
- **Predictor Scope:** Only the 19 original customer, service, and billing predictors were used (`customerID` and derived EDA buckets such as `TenureGroup` and `MonthlyChargesTier` were excluded).

## 3. Limitations & Analytical Caveats
1. **Cross-Sectional Snapshot (No Event Timestamps):** The dataset is a static snapshot rather than longitudinal panel data. We observe whether a customer churned and their tenure at the snapshot, but not exact signup/cancellation dates, seasonality, or competitive price changes.
2. **Observational Associations vs. Causality:** High churn among `Month-to-month`, `Fiber optic`, and `Electronic check` customers reflects strong statistical association, not proven causation. For example, Fiber optic customers without Tech Support churn at 49.37% vs. 22.63% with Tech Support, but self-selection (e.g., more engaged customers buying add-ons) may explain part of that gap.
3. **Multicollinearity in Logistic Regression:** `MonthlyCharges` carries a negative coefficient (`-0.4665`) in the multivariable logistic model even though churned customers have higher average monthly charges (`$74.44` vs. `$61.27`). This occurs because `InternetService_Fiber optic`, `StreamingTV`, `StreamingMovies`, and `TotalCharges` already capture the price tier in the linear model.
4. **No Unverified Uplift Claims:** Potential revenue-at-risk figures represent *observed* monthly recurring revenue (MRR) associated with churned accounts. Actual churn reduction from any retention campaign must be measured via controlled A/B testing or quasi-experimental rollout.
5. **Default Classification Threshold (0.50):** At the 0.50 probability threshold, Logistic Regression achieves 80.62% accuracy and 0.8422 ROC-AUC, with 55.88% recall. Depending on retention campaign economics (cost of outreach vs. customer lifetime value), the decision threshold should be tuned rather than left at 0.50.
