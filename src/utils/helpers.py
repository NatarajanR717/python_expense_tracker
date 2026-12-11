"""Reusable helper functions for formatting and dates."""

from datetime import date, datetime
from src.utils.constants import DATE_FORMAT


def format_currency(amount: float) -> str:
    """Format a numeric amount as Indian Rupees, e.g., 1250.5 -> ₹1,250.50."""
    if amount < 0:
        return f"-₹{abs(amount):,.2f}"
    return f"₹{amount:,.2f}"


def get_today_date_str() -> str:
    """Return today's date as a YYYY-MM-DD string."""
    return date.today().strftime(DATE_FORMAT)


def parse_date(date_str: str) -> date:
    """Parse a YYYY-MM-DD string into a date object."""
    try:
        return datetime.strptime(date_str, DATE_FORMAT).date()
    except (ValueError, TypeError):
        raise ValueError(f"Invalid date '{date_str}'. Use YYYY-MM-DD format.")