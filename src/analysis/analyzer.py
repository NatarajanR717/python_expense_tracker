"""Pandas data cleaning, transformation, and analysis for expenses."""

from typing import Optional

import pandas as pd

from src.models.expense import Expense

EXPENSE_COLUMNS = ["expense_id", "amount", "category", "expense_date", "description"]


def clean_expense_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean raw expense data, fix types, drop invalid rows, and add a month column."""
    if df.empty:
        empty_df = pd.DataFrame(columns=EXPENSE_COLUMNS + ["month"])
        return empty_df

    cleaned = df.copy()
    if "description" not in cleaned.columns:
        cleaned["description"] = ""
    if "expense_id" not in cleaned.columns:
        cleaned["expense_id"] = pd.NA

    cleaned["amount"] = pd.to_numeric(cleaned["amount"], errors="coerce")
    cleaned["expense_date"] = pd.to_datetime(cleaned["expense_date"], errors="coerce")
    cleaned = cleaned.dropna(subset=["amount", "category", "expense_date"])
    cleaned = cleaned[cleaned["amount"] > 0]

    cleaned["category"] = cleaned["category"].astype(str).str.strip()
    cleaned["description"] = cleaned["description"].fillna("").astype(str).str.strip()
    cleaned = cleaned.drop_duplicates()

    cleaned["month"] = cleaned["expense_date"].dt.strftime("%Y-%m")
    cleaned = cleaned.sort_values(by="expense_date", ascending=False).reset_index(drop=True)
    return cleaned


def expenses_to_dataframe(expenses: list[Expense]) -> pd.DataFrame:
    """Convert a list of Expense objects into a cleaned Pandas DataFrame."""
    if not expenses:
        return clean_expense_dataframe(pd.DataFrame())
    raw_df = pd.DataFrame([exp.to_dict() for exp in expenses])
    return clean_expense_dataframe(raw_df)


def load_expenses_from_csv(file_path: str) -> pd.DataFrame:
    """Load expenses from a CSV file and clean the resulting DataFrame."""
    raw_df = pd.read_csv(file_path)
    return clean_expense_dataframe(raw_df)


def export_expenses_to_csv(df: pd.DataFrame, file_path: Optional[str] = None) -> str:
    """Export expenses DataFrame to CSV (file path or CSV string for downloads)."""
    export_df = df.copy()
    if not export_df.empty and pd.api.types.is_datetime64_any_dtype(export_df["expense_date"]):
        export_df["expense_date"] = export_df["expense_date"].dt.strftime("%Y-%m-%d")

    cols = [col for col in EXPENSE_COLUMNS if col in export_df.columns]
    export_df = export_df[cols]
    csv_result = export_df.to_csv(file_path, index=False)
    return "" if csv_result is None else csv_result


def filter_expenses(
    df: pd.DataFrame,
    category: Optional[str] = None,
    month: Optional[str] = None,
) -> pd.DataFrame:
    """Filter expenses by category and/or month ('YYYY-MM')."""
    if df.empty:
        return df.copy()

    filtered = df.copy()
    if category and category != "All":
        filtered = filtered[filtered["category"] == category]
    if month and month != "All":
        filtered = filtered[filtered["month"] == month]
    return filtered.reset_index(drop=True)


def get_total_spending(df: pd.DataFrame) -> float:
    """Return total spending across the DataFrame."""
    if df.empty:
        return 0.0
    return round(float(df["amount"].sum()), 2)


def get_category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate total, count, and average spending per category."""
    columns = ["category", "total_amount", "expense_count", "average_amount"]
    if df.empty:
        return pd.DataFrame(columns=columns)

    summary = df.groupby("category", as_index=False).agg(
        total_amount=("amount", "sum"),
        expense_count=("amount", "count"),
        average_amount=("amount", "mean"),
    )
    summary["total_amount"] = summary["total_amount"].round(2)
    summary["average_amount"] = summary["average_amount"].round(2)
    return summary.sort_values(by="total_amount", ascending=False).reset_index(drop=True)


def _group_sum_sorted(df: pd.DataFrame, group_col: str) -> pd.DataFrame:
    """Group expenses by a time column and return chronological totals."""
    if df.empty:
        return pd.DataFrame(columns=[group_col, "total_amount"])

    summary = (
        df.groupby(group_col, as_index=False)["amount"]
        .sum()
        .rename(columns={"amount": "total_amount"})
    )
    summary["total_amount"] = summary["total_amount"].round(2)
    return summary.sort_values(by=group_col, ascending=True).reset_index(drop=True)


def get_monthly_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total spending per month ('YYYY-MM') in chronological order."""
    return _group_sum_sorted(df, "month")


def get_daily_trend(df: pd.DataFrame) -> pd.DataFrame:
    """Calculate total spending per day in chronological order."""
    return _group_sum_sorted(df, "expense_date")
