"""Execute all SQL analysis scripts against SQLite and validate results against Pandas."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SQL_DIR = PROJECT_ROOT / "sql"
DB_PATH = PROJECT_ROOT / "data" / "processed" / "telco_churn.db"
CLEAN_CSV_PATH = PROJECT_ROOT / "data" / "processed" / "telco_churn_cleaned.csv"
REPORT_MD_PATH = PROJECT_ROOT / "outputs" / "reports" / "sql_query_results.md"
REPORT_JSON_PATH = PROJECT_ROOT / "outputs" / "reports" / "sql_results.json"


def split_sql_statements(sql_text: str) -> list[str]:
    """Split a .sql file into individual non-empty statements."""
    statements = []
    current_lines: list[str] = []
    for line in sql_text.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        current_lines.append(line)
        if stripped.endswith(";"):
            stmt = "\n".join(current_lines).strip()
            if stmt:
                statements.append(stmt)
            current_lines = []
    if current_lines:
        stmt = "\n".join(current_lines).strip()
        if stmt:
            statements.append(stmt)
    return statements


def validate_sql_vs_pandas(conn: sqlite3.Connection, df: pd.DataFrame) -> None:
    """Assert that key SQL metrics match Pandas calculations exactly."""
    sql_overall = pd.read_sql_query(
        """
        SELECT
            COUNT(*) AS total_customers,
            SUM(ChurnFlag) AS churned_customers,
            ROUND(100.0 * SUM(ChurnFlag) / COUNT(*), 2) AS churn_rate_pct,
            ROUND(SUM(MonthlyCharges), 2) AS total_mrr,
            ROUND(SUM(CASE WHEN ChurnFlag = 1 THEN MonthlyCharges ELSE 0 END), 2) AS churned_mrr
        FROM billing_contracts;
        """,
        conn,
    ).iloc[0]

    assert int(sql_overall["total_customers"]) == len(df)
    assert int(sql_overall["churned_customers"]) == int(df["ChurnFlag"].sum())
    assert abs(float(sql_overall["churn_rate_pct"]) - round(df["ChurnFlag"].mean() * 100, 2)) < 1e-6
    assert abs(float(sql_overall["total_mrr"]) - round(df["MonthlyCharges"].sum(), 2)) < 1e-2
    assert abs(
        float(sql_overall["churned_mrr"])
        - round(df.loc[df["ChurnFlag"] == 1, "MonthlyCharges"].sum(), 2)
    ) < 1e-2

    sql_contract = pd.read_sql_query(
        """
        SELECT Contract, COUNT(*) AS n, ROUND(100.0 * SUM(ChurnFlag) / COUNT(*), 2) AS churn_rate_pct
        FROM billing_contracts
        GROUP BY Contract;
        """,
        conn,
    ).set_index("Contract")

    pd_contract = (
        df.groupby("Contract")["ChurnFlag"]
        .agg(n="count", churn_rate_pct=lambda s: round(s.mean() * 100, 2))
    )
    for contract in pd_contract.index:
        assert int(sql_contract.loc[contract, "n"]) == int(pd_contract.loc[contract, "n"])
        assert abs(
            float(sql_contract.loc[contract, "churn_rate_pct"])
            - float(pd_contract.loc[contract, "churn_rate_pct"])
        ) < 1e-6


def df_to_markdown(df: pd.DataFrame) -> str:
    """Format a DataFrame as a GitHub-flavored Markdown table without extra dependencies."""
    headers = [str(c) for c in df.columns]
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for row in df.itertuples(index=False, name=None):
        lines.append("| " + " | ".join(str(val) for val in row) + " |")
    return "\n".join(lines)


def main() -> None:
    sql_files = sorted(SQL_DIR.glob("*.sql"))
    df_clean = pd.read_csv(CLEAN_CSV_PATH)

    all_results: dict[str, list[dict]] = {}
    md_sections: list[str] = ["# SQL Analysis Query Results\n"]

    with sqlite3.connect(DB_PATH) as conn:
        for sql_file in sql_files:
            sql_text = sql_file.read_text(encoding="utf-8")
            statements = split_sql_statements(sql_text)
            md_sections.append(f"## {sql_file.name}\n")

            file_tables = []
            for idx, stmt in enumerate(statements, start=1):
                result_df = pd.read_sql_query(stmt, conn)
                key = f"{sql_file.stem}_q{idx}"
                all_results[key] = result_df.to_dict(orient="records")
                file_tables.append((idx, result_df))

                md_sections.append(f"### Query {idx}\n")
                md_sections.append(df_to_markdown(result_df))
                md_sections.append("\n")

            print(f"Executed {sql_file.name}: {len(statements)} query(ies) succeeded.")

        validate_sql_vs_pandas(conn, df_clean)
        print("SQL vs Pandas cross-validation PASSED.")

    REPORT_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_MD_PATH.write_text("\n".join(md_sections), encoding="utf-8")
    REPORT_JSON_PATH.write_text(json.dumps(all_results, indent=2), encoding="utf-8")

    # Print key tables to stdout for inspection
    for key, rows in all_results.items():
        print(f"\n--- {key} ---")
        print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
