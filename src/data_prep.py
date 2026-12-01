"""Data preparation and SQLite database builder for IBM Telco Customer Churn."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DATA_PATH = PROJECT_ROOT / "data" / "raw" / "Telco-Customer-Churn.csv"
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
SQLITE_DB_PATH = PROJECT_ROOT / "data" / "processed" / "telco_churn.db"
QUALITY_REPORT_PATH = PROJECT_ROOT / "outputs" / "reports" / "data_quality_summary.json"


def assign_tenure_group(tenure: int) -> str:
    """Bucket customer tenure (in months) into business-meaningful cohorts."""
    if tenure <= 12:
        return "0-12 Months"
    if tenure <= 24:
        return "13-24 Months"
    if tenure <= 48:
        return "25-48 Months"
    return "49-72 Months"


def assign_charge_tier(monthly_charges: float) -> str:
    """Bucket monthly charges into four pricing tiers."""
    if monthly_charges < 35.0:
        return "Low (<$35)"
    if monthly_charges < 70.0:
        return "Medium ($35-$69.99)"
    if monthly_charges < 95.0:
        return "High ($70-$94.99)"
    return "Very High ($95+)"


def clean_telco_data(raw_path: Path) -> tuple[pd.DataFrame, dict]:
    """Load raw CSV, clean types/missing values, validate quality, and return DataFrame + audit."""
    df_raw = pd.read_csv(raw_path)

    raw_rows, raw_cols = df_raw.shape
    exact_duplicates = int(df_raw.duplicated().sum())
    duplicate_ids = int(df_raw["customerID"].duplicated().sum())

    df = df_raw.copy()

    # Strip accidental leading/trailing whitespace across all string columns
    str_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip()

    # Coerce TotalCharges to numeric; blank strings become NaN
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    blank_total_charges_mask = df["TotalCharges"].isna()
    blank_total_charges_count = int(blank_total_charges_mask.sum())
    blank_zero_tenure_count = int((blank_total_charges_mask & (df["tenure"] == 0)).sum())

    # All blank TotalCharges occur where tenure == 0 (customers not yet billed a full cycle).
    # Impute to 0.0 instead of dropping valid customer records.
    df.loc[blank_total_charges_mask & (df["tenure"] == 0), "TotalCharges"] = 0.0

    # Drop any exact duplicates if they existed (0 in this dataset)
    df = df.drop_duplicates().reset_index(drop=True)

    # Standardize target & helper features
    df["SeniorCitizen"] = df["SeniorCitizen"].astype(int)
    df["SeniorCitizenLabel"] = np.where(df["SeniorCitizen"] == 1, "Yes", "No")
    df["ChurnFlag"] = np.where(df["Churn"] == "Yes", 1, 0)
    df["TenureGroup"] = df["tenure"].apply(assign_tenure_group)
    df["MonthlyChargesTier"] = df["MonthlyCharges"].apply(assign_charge_tier)

    # Count active add-on services (excluding core PhoneService and InternetService)
    addon_cols = [
        "OnlineSecurity",
        "OnlineBackup",
        "DeviceProtection",
        "TechSupport",
        "StreamingTV",
        "StreamingMovies",
    ]
    df["AddonServiceCount"] = (df[addon_cols] == "Yes").sum(axis=1)

    # Validation checks
    assert df["customerID"].is_unique, "customerID must be unique"
    assert set(df["Churn"].unique()) == {"Yes", "No"}, "Unexpected Churn values"
    assert int(df.isna().sum().sum()) == 0, "Cleaned dataset must have zero missing values"
    assert (df["tenure"] >= 0).all(), "Tenure must be non-negative"
    assert (df["MonthlyCharges"] > 0).all(), "MonthlyCharges must be positive"
    assert (df["TotalCharges"] >= 0).all(), "TotalCharges must be non-negative"

    audit = {
        "raw_rows": raw_rows,
        "raw_columns": raw_cols,
        "cleaned_rows": int(df.shape[0]),
        "cleaned_columns": int(df.shape[1]),
        "exact_duplicates_found": exact_duplicates,
        "duplicate_customer_ids_found": duplicate_ids,
        "blank_total_charges_found": blank_total_charges_count,
        "blank_total_charges_with_zero_tenure": blank_zero_tenure_count,
        "missing_values_after_cleaning": int(df.isna().sum().sum()),
        "churn_yes_count": int((df["ChurnFlag"] == 1).sum()),
        "churn_no_count": int((df["ChurnFlag"] == 0).sum()),
        "overall_churn_rate_pct": round(float(df["ChurnFlag"].mean() * 100), 2),
    }

    return df, audit


def build_sqlite_database(df: pd.DataFrame, db_path: Path) -> None:
    """Persist cleaned dataset into a normalized 3-table SQLite database."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    if db_path.exists():
        db_path.unlink()

    customers = df[
        [
            "customerID",
            "gender",
            "SeniorCitizen",
            "SeniorCitizenLabel",
            "Partner",
            "Dependents",
            "tenure",
            "TenureGroup",
        ]
    ].rename(columns={"customerID": "customer_id"})

    services = df[
        [
            "customerID",
            "PhoneService",
            "MultipleLines",
            "InternetService",
            "OnlineSecurity",
            "OnlineBackup",
            "DeviceProtection",
            "TechSupport",
            "StreamingTV",
            "StreamingMovies",
            "AddonServiceCount",
        ]
    ].rename(columns={"customerID": "customer_id"})

    billing_contracts = df[
        [
            "customerID",
            "Contract",
            "PaperlessBilling",
            "PaymentMethod",
            "MonthlyCharges",
            "MonthlyChargesTier",
            "TotalCharges",
            "Churn",
            "ChurnFlag",
        ]
    ].rename(columns={"customerID": "customer_id"})

    with sqlite3.connect(db_path) as conn:
        customers.to_sql("customers", conn, if_exists="replace", index=False)
        services.to_sql("services", conn, if_exists="replace", index=False)
        billing_contracts.to_sql("billing_contracts", conn, if_exists="replace", index=False)

        conn.execute("CREATE UNIQUE INDEX idx_customers_id ON customers(customer_id);")
        conn.execute("CREATE UNIQUE INDEX idx_services_id ON services(customer_id);")
        conn.execute("CREATE UNIQUE INDEX idx_billing_id ON billing_contracts(customer_id);")


def main() -> None:
    CLEAN_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    QUALITY_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    df_clean, audit = clean_telco_data(RAW_DATA_PATH)
    df_clean.to_csv(CLEAN_DATA_PATH, index=False)
    build_sqlite_database(df_clean, SQLITE_DB_PATH)

    with open(QUALITY_REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(audit, f, indent=2)

    print("Data preparation complete.")
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
