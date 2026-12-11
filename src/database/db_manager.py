"""SQLite database manager for persisting expenses."""

from contextlib import contextmanager
from pathlib import Path
import sqlite3
from typing import Iterator

from src.models.expense import Expense
from src.utils.constants import DB_PATH


class DBManager:
    """Handles SQLite connection lifecycle and CRUD operations for expenses."""

    def __init__(self, db_path: str = DB_PATH) -> None:
        self.db_path = db_path
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.create_table()

    @contextmanager
    def _get_connection(self) -> Iterator[sqlite3.Connection]:
        """Open a SQLite connection, commit/rollback transactions, and always close it."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            with conn:
                yield conn
        finally:
            conn.close()

    def create_table(self) -> None:
        """Create the expenses table if it does not already exist."""
        query = """
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                expense_date TEXT NOT NULL,
                description TEXT DEFAULT ''
            )
        """
        with self._get_connection() as conn:
            conn.execute(query)

    def add_expense(self, expense: Expense) -> Expense:
        """Insert a new expense into SQLite and attach the generated ID."""
        query = """
            INSERT INTO expenses (amount, category, expense_date, description)
            VALUES (?, ?, ?, ?)
        """
        params = (
            expense.amount,
            expense.category,
            expense.expense_date,
            expense.description,
        )
        with self._get_connection() as conn:
            cursor = conn.execute(query, params)
            expense.expense_id = cursor.lastrowid
        return expense

    def get_all_expenses(self) -> list[Expense]:
        """Fetch all expenses ordered from newest date to oldest."""
        query = """
            SELECT id, amount, category, expense_date, description
            FROM expenses
            ORDER BY expense_date DESC, id DESC
        """
        with self._get_connection() as conn:
            rows = conn.execute(query).fetchall()
        return [self._row_to_expense(row) for row in rows]

    def update_expense(self, expense: Expense) -> bool:
        """Update an existing expense by ID. Returns True if a row was updated."""
        if expense.expense_id is None:
            raise ValueError("Cannot update an expense without an expense_id.")

        query = """
            UPDATE expenses
            SET amount = ?, category = ?, expense_date = ?, description = ?
            WHERE id = ?
        """
        params = (
            expense.amount,
            expense.category,
            expense.expense_date,
            expense.description,
            expense.expense_id,
        )
        with self._get_connection() as conn:
            cursor = conn.execute(query, params)
            return cursor.rowcount > 0

    def delete_expense(self, expense_id: int) -> bool:
        """Delete an expense by ID. Returns True if a row was deleted."""
        query = "DELETE FROM expenses WHERE id = ?"
        with self._get_connection() as conn:
            cursor = conn.execute(query, (expense_id,))
            return cursor.rowcount > 0

    @staticmethod
    def _row_to_expense(row: sqlite3.Row) -> Expense:
        """Convert a SQLite row into an Expense model instance."""
        return Expense(
            expense_id=row["id"],
            amount=row["amount"],
            category=row["category"],
            expense_date=row["expense_date"],
            description=row["description"] or "",
        )
