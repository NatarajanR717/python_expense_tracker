"""Unit tests for the Expense model and helper utilities."""

import pytest

from src.models.expense import Expense
from src.utils.helpers import format_currency, parse_date


def test_create_valid_expense() -> None:
    expense = Expense(150.555, "Food", "2026-12-12", "  Lunch  ", expense_id=1)

    assert expense.expense_id == 1
    assert expense.amount == 150.56
    assert expense.category == "Food"
    assert expense.expense_date == "2026-12-12"
    assert expense.description == "Lunch"


def test_expense_to_dict() -> None:
    expense = Expense(200, "Travel", "2026-12-10", "Metro", expense_id=5)
    assert expense.to_dict() == {
        "expense_id": 5,
        "amount": 200.0,
        "category": "Travel",
        "expense_date": "2026-12-10",
        "description": "Metro",
    }


@pytest.mark.parametrize("bad_amount", [0, -50, "100", True, False])
def test_invalid_amount_raises_value_error(bad_amount) -> None:
    with pytest.raises(ValueError):
        Expense(bad_amount, "Food", "2026-12-12")


def test_invalid_category_raises_value_error() -> None:
    with pytest.raises(ValueError):
        Expense(100, "Games", "2026-12-12")


@pytest.mark.parametrize("bad_date", ["2026-02-30", "12-12-2026", "not-a-date", 12345])
def test_invalid_date_raises_value_error(bad_date) -> None:
    with pytest.raises(ValueError):
        Expense(100, "Food", bad_date)


def test_format_currency() -> None:
    assert format_currency(5000) == "₹5,000.00"
    assert format_currency(-250.5) == "-₹250.50"


def test_parse_date() -> None:
    parsed = parse_date("2026-12-12")
    assert (parsed.year, parsed.month, parsed.day) == (2026, 12, 12)
