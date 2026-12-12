"""Unit tests for SQLite DBManager and ExpenseService."""

import pytest

from src.database.db_manager import DBManager
from src.models.expense import Expense
from src.services.expense_service import ExpenseService


def test_db_add_and_fetch_ordered_expenses(tmp_path) -> None:
    db = DBManager(str(tmp_path / "test.db"))
    db.add_expense(Expense(100, "Food", "2026-12-01", "Breakfast"))
    db.add_expense(Expense(300, "Travel", "2026-12-10", "Cab"))

    results = db.get_all_expenses()
    assert len(results) == 2
    assert results[0].expense_date == "2026-12-10"
    assert results[1].expense_date == "2026-12-01"


def test_db_update_and_delete(tmp_path) -> None:
    db = DBManager(str(tmp_path / "test.db"))
    added = db.add_expense(Expense(250, "Bills", "2026-12-05", "Power"))

    added.amount = 300.0
    assert db.update_expense(added) is True
    assert db.get_all_expenses()[0].amount == 300.0

    assert db.delete_expense(added.expense_id) is True
    assert db.delete_expense(999) is False
    assert db.get_all_expenses() == []


def test_service_persists_across_instances_and_computes_total(tmp_path) -> None:
    db_file = str(tmp_path / "service.db")
    svc1 = ExpenseService(DBManager(db_file))
    e1 = svc1.add_expense(150, "Food", "2026-12-10", "Lunch")
    svc1.add_expense(350, "Shopping", "2026-12-11", "Book")

    svc2 = ExpenseService(DBManager(db_file))
    assert svc2.get_total_expenses() == 500.0

    svc2.update_expense(e1.expense_id, 200, "Food", "2026-12-10", "Lunch + Tea")
    assert svc2.get_total_expenses() == 550.0

    with pytest.raises(ValueError):
        svc2.delete_expense(999)
