# Dataset Attribution & License

## Dataset Overview
- **Name:** IBM Telco Customer Churn Dataset (`Telco-Customer-Churn.csv`)
- **Records:** 7,043 customer accounts
- **Features:** 21 columns (19 predictor attributes, 1 unique identifier `customerID`, and 1 binary target `Churn`)
- **Domain:** Telecommunications (residential phone and internet services)

## Source
- **Repository:** IBM Developer (`telco-customer-churn-on-icp4d`)
- **Direct Raw URL:** `https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv`
- **Local Raw File:** `data/raw/Telco-Customer-Churn.csv` (970,457 bytes, preserved unmodified)

## License
- **License:** Apache License, Version 2.0
- **License URL:** `https://github.com/IBM/telco-customer-churn-on-icp4d/blob/master/LICENSE`
- **Usage:** Permitted for reproduction, derivative analysis, and public portfolio distribution under the terms of the Apache 2.0 License.

## Schema Summary
- **Demographics:** `customerID`, `gender`, `SeniorCitizen` (0/1), `Partner`, `Dependents`
- **Account & Tenure:** `tenure` (months with company, 0–72), `Contract` (`Month-to-month`, `One year`, `Two year`), `PaperlessBilling`, `PaymentMethod`
- **Services:** `PhoneService`, `MultipleLines`, `InternetService` (`DSL`, `Fiber optic`, `No`), `OnlineSecurity`, `OnlineBackup`, `DeviceProtection`, `TechSupport`, `StreamingTV`, `StreamingMovies`
- **Billing & Target:** `MonthlyCharges` (USD), `TotalCharges` (USD), `Churn` (`Yes` / `No`)
