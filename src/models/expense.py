"""Expense data model with input validation."""

from datetime import datetime
from typing import Optional

from src.utils.constants import DATE_FORMAT, EXPENSE_CATEGORIES


class Expense:
    """Represents a single expense entry."""

    def __init__(
        self,
        amount: float,
        category: str,
        expense_date: str,
        description: str = "",
        expense_id: Optional[int] = None,
    ) -> None:
        self._validate_amount(amount)
        self._validate_category(category)
        self._validate_date(expense_date)

        self.amount = round(float(amount), 2)
        self.category = category
        self.expense_date = expense_date
        self.description = (description or "").strip()
        self.expense_id = expense_id

    @staticmethod
    def _validate_amount(amount: float) -> None:
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise ValueError("Amount must be a number.")
        if amount <= 0:
            raise ValueError("Amount must be greater than 0.")

    @staticmethod
    def _validate_category(category: str) -> None:
        if category not in EXPENSE_CATEGORIES:
            raise ValueError(
                f"Invalid category '{category}'. Choose from: {', '.join(EXPENSE_CATEGORIES)}"
            )

    @staticmethod
    def _validate_date(expense_date: str) -> None:
        try:
            datetime.strptime(expense_date, DATE_FORMAT)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid date '{expense_date}'. Use YYYY-MM-DD format.")

    def to_dict(self) -> dict:
        """Convert the expense into a dictionary."""
        return {
            "expense_id": self.expense_id,
            "amount": self.amount,
            "category": self.category,
            "expense_date": self.expense_date,
            "description": self.description,
        }

    def __repr__(self) -> str:
        return (
            f"Expense(id={self.expense_id}, amount={self.amount}, "
            f"category='{self.category}', date='{self.expense_date}')"
        )
