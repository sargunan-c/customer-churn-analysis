"""Exploratory Data Analysis (EDA) and chart generation for Telco Customer Churn."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
CHARTS_DIR = PROJECT_ROOT / "outputs" / "charts"
EDA_SUMMARY_PATH = PROJECT_ROOT / "outputs" / "reports" / "eda_summary.json"

sns.set_theme(style="whitegrid", context="notebook")
PALETTE = {"No": "#2A9D8F", "Yes": "#E76F51"}


def annotate_bars(ax: plt.Axes, fmt: str = "{:.1f}%", offset: float = 1.2) -> None:
    """Add value labels above vertical bars."""
    for patch in ax.patches:
        height = patch.get_height()
        if height > 0:
            ax.text(
                patch.get_x() + patch.get_width() / 2.0,
                height + offset,
                fmt.format(height),
                ha="center",
                va="bottom",
                fontsize=9,
                fontweight="bold",
            )


def plot_overall_churn_and_mrr(df: pd.DataFrame, out_path: Path) -> None:
    """Plot overall churn rate and monthly recurring revenue (MRR) split."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    counts = df["Churn"].value_counts().reindex(["No", "Yes"])
    pcts = counts / len(df) * 100.0
    bars0 = axes[0].bar(
        ["Retained (No)", "Churned (Yes)"],
        counts.values,
        color=[PALETTE["No"], PALETTE["Yes"]],
        width=0.55,
    )
    axes[0].set_title("Customer Count & Churn Rate (N = 7,043)", fontsize=12, fontweight="bold")
    axes[0].set_ylabel("Number of Customers")
    axes[0].set_ylim(0, counts.max() * 1.18)
    for bar, cnt, pct in zip(bars0, counts.values, pcts.values):
        axes[0].text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 90,
            f"{cnt:,}\n({pct:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    mrr = df.groupby("Churn")["MonthlyCharges"].sum().reindex(["No", "Yes"])
    mrr_pcts = mrr / mrr.sum() * 100.0
    bars1 = axes[1].bar(
        ["Retained MRR", "Churned MRR"],
        mrr.values,
        color=[PALETTE["No"], PALETTE["Yes"]],
        width=0.55,
    )
    axes[1].set_title("Monthly Recurring Revenue (MRR) Exposure", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Monthly Charges ($)")
    axes[1].set_ylim(0, mrr.max() * 1.18)
    for bar, val, pct in zip(bars1, mrr.values, mrr_pcts.values):
        axes[1].text(
            bar.get_x() + bar.get_width() / 2.0,
            bar.get_height() + 5000,
            f"${val:,.2f}\n({pct:.2f}%)",
            ha="center",
            va="bottom",
            fontsize=10,
            fontweight="bold",
        )

    fig.suptitle("Overall Customer Churn & Revenue Impact", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_contract_and_payment(df: pd.DataFrame, out_path: Path) -> None:
    """Plot churn rate by Contract type and Payment Method."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    contract_order = ["Month-to-month", "One year", "Two year"]
    contract_rates = (
        df.groupby("Contract")["ChurnFlag"].mean().reindex(contract_order) * 100.0
    )
    sns.barplot(
        x=contract_rates.index,
        y=contract_rates.values,
        hue=contract_rates.index,
        palette=["#E76F51", "#F4A261", "#2A9D8F"],
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Churn Rate by Contract Type", fontsize=12, fontweight="bold")
    axes[0].set_ylabel("Churn Rate (%)")
    axes[0].set_xlabel("Contract Type")
    axes[0].set_ylim(0, 52)
    annotate_bars(axes[0], "{:.2f}%", offset=1.0)

    pay_rates = (
        df.groupby("PaymentMethod")["ChurnFlag"]
        .mean()
        .sort_values(ascending=False)
        * 100.0
    )
    short_labels = [
        lbl.replace(" (automatic)", "\n(auto)") for lbl in pay_rates.index
    ]
    sns.barplot(
        x=short_labels,
        y=pay_rates.values,
        hue=short_labels,
        palette=["#E76F51", "#F4A261", "#457B9D", "#2A9D8F"],
        legend=False,
        ax=axes[1],
    )
    axes[1].set_title("Churn Rate by Payment Method", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Churn Rate (%)")
    axes[1].set_xlabel("Payment Method")
    axes[1].set_ylim(0, 54)
    annotate_bars(axes[1], "{:.2f}%", offset=1.0)

    fig.suptitle("Contract Commitment & Payment Method vs. Churn", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_tenure_and_charges(df: pd.DataFrame, out_path: Path) -> None:
    """Plot tenure and monthly charges distributions split by Churn status."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    sns.kdeplot(
        data=df,
        x="tenure",
        hue="Churn",
        palette=PALETTE,
        fill=True,
        common_norm=False,
        alpha=0.35,
        linewidth=2,
        ax=axes[0],
    )
    axes[0].set_title("Tenure Distribution by Churn Status", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Tenure (Months)")
    axes[0].set_ylabel("Density")

    sns.kdeplot(
        data=df,
        x="MonthlyCharges",
        hue="Churn",
        palette=PALETTE,
        fill=True,
        common_norm=False,
        alpha=0.35,
        linewidth=2,
        ax=axes[1],
    )
    axes[1].set_title("Monthly Charges Distribution by Churn Status", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Monthly Charges ($)")
    axes[1].set_ylabel("Density")

    fig.suptitle("Customer Tenure & Monthly Charges Patterns", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_internet_and_addons(df: pd.DataFrame, out_path: Path) -> None:
    """Plot churn rate by Internet Service and number of add-on services."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    inet_order = ["Fiber optic", "DSL", "No"]
    inet_rates = df.groupby("InternetService")["ChurnFlag"].mean().reindex(inet_order) * 100.0
    sns.barplot(
        x=inet_rates.index,
        y=inet_rates.values,
        hue=inet_rates.index,
        palette=["#E76F51", "#F4A261", "#2A9D8F"],
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Churn Rate by Internet Service", fontsize=12, fontweight="bold")
    axes[0].set_ylabel("Churn Rate (%)")
    axes[0].set_xlabel("Internet Service")
    axes[0].set_ylim(0, 50)
    annotate_bars(axes[0], "{:.2f}%", offset=1.0)

    inet_only = df[df["InternetService"] != "No"]
    tech_rates = (
        inet_only.groupby(["InternetService", "TechSupport"])["ChurnFlag"]
        .mean()
        .reset_index()
    )
    tech_rates["ChurnPct"] = tech_rates["ChurnFlag"] * 100.0
    sns.barplot(
        data=tech_rates,
        x="InternetService",
        y="ChurnPct",
        hue="TechSupport",
        palette={"No": "#E76F51", "Yes": "#2A9D8F"},
        ax=axes[1],
    )
    axes[1].set_title("Internet Churn Rate With vs. Without Tech Support", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Churn Rate (%)")
    axes[1].set_xlabel("Internet Service")
    axes[1].set_ylim(0, 58)
    annotate_bars(axes[1], "{:.2f}%", offset=1.0)

    fig.suptitle("Internet Service & Support Add-Ons vs. Churn", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def plot_tenure_cohorts_and_revenue(df: pd.DataFrame, out_path: Path) -> None:
    """Plot churn rate by TenureGroup and average TotalCharges by Churn & Contract."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    tenure_order = ["0-12 Months", "13-24 Months", "25-48 Months", "49-72 Months"]
    tenure_rates = df.groupby("TenureGroup")["ChurnFlag"].mean().reindex(tenure_order) * 100.0
    sns.barplot(
        x=tenure_rates.index,
        y=tenure_rates.values,
        hue=tenure_rates.index,
        palette=["#E76F51", "#F4A261", "#457B9D", "#2A9D8F"],
        legend=False,
        ax=axes[0],
    )
    axes[0].set_title("Churn Rate by Tenure Cohort", fontsize=12, fontweight="bold")
    axes[0].set_ylabel("Churn Rate (%)")
    axes[0].set_xlabel("Tenure Cohort")
    axes[0].set_ylim(0, 56)
    annotate_bars(axes[0], "{:.2f}%", offset=1.0)

    contract_order = ["Month-to-month", "One year", "Two year"]
    sns.boxplot(
        data=df,
        x="Contract",
        y="TotalCharges",
        hue="Churn",
        order=contract_order,
        palette=PALETTE,
        ax=axes[1],
    )
    axes[1].set_title("Lifetime Total Charges by Contract & Churn", fontsize=12, fontweight="bold")
    axes[1].set_ylabel("Total Charges ($)")
    axes[1].set_xlabel("Contract Type")

    fig.suptitle("Customer Lifecycle & Cumulative Revenue Patterns", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def compute_eda_summary(df: pd.DataFrame) -> dict:
    """Compute structured EDA metrics for reporting and validation."""
    summary = {
        "n_customers": int(len(df)),
        "overall_churn_rate_pct": round(float(df["ChurnFlag"].mean() * 100), 2),
        "tenure_median_retained": float(df.loc[df["ChurnFlag"] == 0, "tenure"].median()),
        "tenure_median_churned": float(df.loc[df["ChurnFlag"] == 1, "tenure"].median()),
        "monthly_charges_mean_retained": round(float(df.loc[df["ChurnFlag"] == 0, "MonthlyCharges"].mean()), 2),
        "monthly_charges_mean_churned": round(float(df.loc[df["ChurnFlag"] == 1, "MonthlyCharges"].mean()), 2),
        "total_charges_mean_retained": round(float(df.loc[df["ChurnFlag"] == 0, "TotalCharges"].mean()), 2),
        "total_charges_mean_churned": round(float(df.loc[df["ChurnFlag"] == 1, "TotalCharges"].mean()), 2),
        "churn_by_contract_pct": (df.groupby("Contract")["ChurnFlag"].mean() * 100).round(2).to_dict(),
        "churn_by_internet_pct": (df.groupby("InternetService")["ChurnFlag"].mean() * 100).round(2).to_dict(),
        "churn_by_payment_pct": (df.groupby("PaymentMethod")["ChurnFlag"].mean() * 100).round(2).to_dict(),
        "churn_by_tenure_group_pct": (df.groupby("TenureGroup")["ChurnFlag"].mean() * 100).round(2).to_dict(),
        "churn_by_senior_citizen_pct": (df.groupby("SeniorCitizenLabel")["ChurnFlag"].mean() * 100).round(2).to_dict(),
        "churn_by_paperless_billing_pct": (df.groupby("PaperlessBilling")["ChurnFlag"].mean() * 100).round(2).to_dict(),
        "churn_by_online_security_pct": (df.groupby("OnlineSecurity")["ChurnFlag"].mean() * 100).round(2).to_dict(),
    }
    return summary


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    EDA_SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(CLEAN_DATA_PATH)

    plot_overall_churn_and_mrr(df, CHARTS_DIR / "01_overall_churn_and_mrr.png")
    plot_contract_and_payment(df, CHARTS_DIR / "02_churn_by_contract_and_payment.png")
    plot_tenure_and_charges(df, CHARTS_DIR / "03_tenure_and_monthly_charges_distribution.png")
    plot_internet_and_addons(df, CHARTS_DIR / "04_internet_service_and_addons.png")
    plot_tenure_cohorts_and_revenue(df, CHARTS_DIR / "05_customer_lifetime_and_revenue.png")

    summary = compute_eda_summary(df)
    EDA_SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print("EDA charts and summary generated successfully.")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
