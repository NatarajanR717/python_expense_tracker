"""Business logic layer for managing expenses."""

from typing import Optional

from src.database.db_manager import DBManager
from src.models.expense import Expense


class ExpenseService:
    """Handles expense validation, management, and basic summaries."""

    def __init__(self, db_manager: Optional[DBManager] = None) -> None:
        self._db = db_manager or DBManager()

    def add_expense(
        self,
        amount: float,
        category: str,
        expense_date: str,
        description: str = "",
    ) -> Expense:
        """Validate and persist a new expense."""
        expense = Expense(
            amount=amount,
            category=category,
            expense_date=expense_date,
            description=description,
        )
        return self._db.add_expense(expense)

    def get_all_expenses(self) -> list[Expense]:
        """Return all persisted expenses."""
        return self._db.get_all_expenses()

    def update_expense(
        self,
        expense_id: int,
        amount: float,
        category: str,
        expense_date: str,
        description: str = "",
    ) -> Expense:
        """Update an existing expense by ID after validating new values."""
        expense = Expense(
            amount=amount,
            category=category,
            expense_date=expense_date,
            description=description,
            expense_id=expense_id,
        )
        if not self._db.update_expense(expense):
            raise ValueError(f"Expense with ID {expense_id} not found.")
        return expense

    def delete_expense(self, expense_id: int) -> None:
        """Delete an expense by ID."""
        if not self._db.delete_expense(expense_id):
            raise ValueError(f"Expense with ID {expense_id} not found.")

    def get_total_expenses(self) -> float:
        """Return the total sum of all expenses."""
        return round(sum(exp.amount for exp in self.get_all_expenses()), 2)
