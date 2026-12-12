"""Unit tests for Pandas analysis and CSV functions."""

import pandas as pd

from src.analysis.analyzer import (
    clean_expense_dataframe,
    expenses_to_dataframe,
    export_expenses_to_csv,
    filter_expenses,
    get_category_summary,
    get_daily_trend,
    get_monthly_summary,
    get_total_spending,
    load_expenses_from_csv,
)
from src.models.expense import Expense


def _sample_expenses() -> list[Expense]:
    return [
        Expense(150, "Food", "2026-11-28", "Breakfast", 1),
        Expense(450, "Travel", "2026-11-29", "Cab", 2),
        Expense(300, "Food", "2026-12-10", "Dinner", 3),
        Expense(1200, "Bills", "2026-12-10", "WiFi", 4),
        Expense(200, "Food", "2026-12-11", "Coffee", 5),
    ]


def test_empty_dataframe_handling() -> None:
    df = expenses_to_dataframe([])
    assert df.empty
    assert get_total_spending(df) == 0.0
    assert get_category_summary(df).empty
    assert get_monthly_summary(df).empty
    assert get_daily_trend(df).empty


def test_clean_dataframe_drops_invalid_and_fills_missing() -> None:
    raw_df = pd.DataFrame(
        [
            {"amount": "250", "category": "Food", "expense_date": "2026-12-01", "description": None},
            {"amount": "250", "category": "Food", "expense_date": "2026-12-01", "description": None},
            {"amount": "bad", "category": "Food", "expense_date": "2026-12-02", "description": "Invalid"},
            {"amount": -20, "category": "Travel", "expense_date": "2026-12-03", "description": "Negative"},
        ]
    )
    cleaned = clean_expense_dataframe(raw_df)
    assert len(cleaned) == 1
    assert cleaned.iloc[0]["amount"] == 250.0
    assert cleaned.iloc[0]["description"] == ""
    assert cleaned.iloc[0]["month"] == "2026-12"


def test_summaries_and_filtering() -> None:
    df = expenses_to_dataframe(_sample_expenses())
    assert get_total_spending(df) == 2300.0

    cat_summary = get_category_summary(df)
    assert cat_summary.iloc[0]["category"] == "Bills"
    assert cat_summary.iloc[0]["total_amount"] == 1200.0

    monthly = get_monthly_summary(df)
    assert monthly["month"].tolist() == ["2026-11", "2026-12"]
    assert monthly["total_amount"].tolist() == [600.0, 1700.0]

    daily = get_daily_trend(df)
    dec_10 = daily[daily["expense_date"] == pd.Timestamp("2026-12-10")]
    assert dec_10["total_amount"].iloc[0] == 1500.0

    filtered = filter_expenses(df, category="Food", month="2026-12")
    assert len(filtered) == 2
    assert get_total_spending(filtered) == 500.0


def test_csv_export_and_reload(tmp_path) -> None:
    df = expenses_to_dataframe(_sample_expenses())
    csv_file = tmp_path / "report.csv"
    export_expenses_to_csv(df, str(csv_file))

    reloaded = load_expenses_from_csv(str(csv_file))
    assert len(reloaded) == 5
    assert get_total_spending(reloaded) == 2300.0
