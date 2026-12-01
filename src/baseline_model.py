"""Baseline Logistic Regression model for Telco Customer Churn prediction."""

from __future__ import annotations

import json
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
    roc_curve,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

PROJECT_ROOT = Path(__file__).resolve().parents[1]
CLEAN_DATA_PATH = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
MODEL_PATH = PROJECT_ROOT / "models" / "baseline_logistic_regression.joblib"
EVAL_REPORT_PATH = PROJECT_ROOT / "outputs" / "reports" / "model_evaluation.json"
EVAL_CHART_PATH = PROJECT_ROOT / "outputs" / "charts" / "06_model_evaluation.png"

NUMERIC_FEATURES = ["tenure", "MonthlyCharges", "TotalCharges"]
CATEGORICAL_FEATURES = [
    "gender",
    "SeniorCitizen",
    "Partner",
    "Dependents",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod",
]


def evaluate_classifier(name: str, y_true: np.ndarray, y_pred: np.ndarray, y_prob: np.ndarray) -> dict:
    """Compute standard binary classification metrics."""
    cm = confusion_matrix(y_true, y_pred)
    tn, fp, fn, tp = int(cm[0, 0]), int(cm[0, 1]), int(cm[1, 0]), int(cm[1, 1])
    specificity = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    return {
        "model": name,
        "accuracy": round(float(accuracy_score(y_true, y_pred)), 4),
        "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
        "specificity": round(float(specificity), 4),
        "f1_score": round(float(f1_score(y_true, y_pred, zero_division=0)), 4),
        "roc_auc": round(float(roc_auc_score(y_true, y_prob)), 4),
        "confusion_matrix": {
            "tn": tn,
            "fp": fp,
            "fn": fn,
            "tp": tp,
        },
    }


def plot_evaluation(
    y_test: np.ndarray,
    lr_pred: np.ndarray,
    lr_prob: np.ndarray,
    lr_auc: float,
    coef_df: pd.DataFrame,
    out_path: Path,
) -> None:
    """Plot confusion matrix, ROC curve, and top Logistic Regression coefficients."""
    fig, axes = plt.subplots(1, 3, figsize=(17, 5))

    # 1. Confusion Matrix
    cm = confusion_matrix(y_test, lr_pred)
    sns.heatmap(
        cm,
        annot=True,
        fmt="d",
        cmap="Blues",
        cbar=False,
        xticklabels=["Retained (0)", "Churned (1)"],
        yticklabels=["Retained (0)", "Churned (1)"],
        ax=axes[0],
    )
    axes[0].set_title("Confusion Matrix (Test Set)", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Predicted Label")
    axes[0].set_ylabel("True Label")

    # 2. ROC Curve
    fpr, tpr, _ = roc_curve(y_test, lr_prob)
    axes[1].plot(fpr, tpr, color="#E76F51", lw=2.2, label=f"Logistic Regression (AUC = {lr_auc:.3f})")
    axes[1].plot([0, 1], [0, 1], color="#6C757D", lw=1.5, linestyle="--", label="Majority Baseline (AUC = 0.500)")
    axes[1].set_title("ROC Curve (Test Set)", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("False Positive Rate")
    axes[1].set_ylabel("True Positive Rate")
    axes[1].legend(loc="lower right")
    axes[1].grid(True, alpha=0.3)

    # 3. Top Coefficients
    top_pos = coef_df.sort_values("coefficient", ascending=False).head(6)
    top_neg = coef_df.sort_values("coefficient", ascending=True).head(6)
    top_combined = pd.concat([top_pos, top_neg]).sort_values("coefficient")
    colors = ["#2A9D8F" if c < 0 else "#E76F51" for c in top_combined["coefficient"]]
    axes[2].barh(top_combined["feature"], top_combined["coefficient"], color=colors)
    axes[2].axvline(0, color="black", linewidth=0.8)
    axes[2].set_title("Top Log-Odds Drivers (Standardized)", fontsize=12, fontweight="bold")
    axes[2].set_xlabel("Logistic Regression Coefficient")

    fig.suptitle("Baseline Churn Prediction Model Evaluation", fontsize=14, fontweight="bold", y=1.02)
    fig.tight_layout()
    fig.savefig(out_path, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVAL_REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    EVAL_CHART_PATH.parent.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(CLEAN_DATA_PATH)
    df["SeniorCitizen"] = df["SeniorCitizen"].astype(str)

    X = df[NUMERIC_FEATURES + CATEGORICAL_FEATURES]
    y = df["ChurnFlag"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), NUMERIC_FEATURES),
            (
                "cat",
                OneHotEncoder(handle_unknown="ignore", drop="first"),
                CATEGORICAL_FEATURES,
            ),
        ]
    )

    # 1. Majority-class baseline
    dummy_pipe = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", DummyClassifier(strategy="most_frequent")),
        ]
    )
    dummy_pipe.fit(X_train, y_train)
    dummy_pred = dummy_pipe.predict(X_test)
    dummy_prob = dummy_pipe.predict_proba(X_test)[:, 1]
    dummy_metrics = evaluate_classifier("Majority Baseline (DummyClassifier)", y_test, dummy_pred, dummy_prob)

    # 2. Baseline Logistic Regression
    lr_pipe = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("classifier", LogisticRegression(max_iter=1000, random_state=42)),
        ]
    )
    lr_pipe.fit(X_train, y_train)
    lr_pred = lr_pipe.predict(X_test)
    lr_prob = lr_pipe.predict_proba(X_test)[:, 1]
    lr_metrics = evaluate_classifier("Logistic Regression (Default Threshold 0.5)", y_test, lr_pred, lr_prob)

    # Extract feature coefficients
    ohe = lr_pipe.named_steps["preprocessor"].named_transformers_["cat"]
    feature_names = NUMERIC_FEATURES + list(ohe.get_feature_names_out(CATEGORICAL_FEATURES))
    coefs = lr_pipe.named_steps["classifier"].coef_[0]
    coef_df = pd.DataFrame(
        {
            "feature": feature_names,
            "coefficient": coefs,
            "odds_ratio": np.exp(coefs),
        }
    ).sort_values("coefficient", ascending=False)

    joblib.dump(lr_pipe, MODEL_PATH)
    plot_evaluation(y_test, lr_pred, lr_prob, lr_metrics["roc_auc"], coef_df, EVAL_CHART_PATH)

    report = {
        "split": {
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "train_churn_rate_pct": round(float(y_train.mean() * 100), 2),
            "test_churn_rate_pct": round(float(y_test.mean() * 100), 2),
        },
        "majority_baseline": dummy_metrics,
        "logistic_regression": lr_metrics,
        "top_positive_drivers": coef_df.head(8).round(4).to_dict(orient="records"),
        "top_negative_drivers": coef_df.tail(8).sort_values("coefficient").round(4).to_dict(orient="records"),
    }

    EVAL_REPORT_PATH.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print("Model training & evaluation complete.")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
