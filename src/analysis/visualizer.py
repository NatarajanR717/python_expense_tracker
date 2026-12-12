"""Matplotlib chart generators for expense visualization."""

import matplotlib.pyplot as plt
import pandas as pd


def _create_empty_figure(title: str, message: str = "No expense data available") -> plt.Figure:
    """Create a clean placeholder figure when there is no data to plot."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.text(0.5, 0.5, message, ha="center", va="center", fontsize=12, color="gray")
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.axis("off")
    fig.tight_layout()
    return fig


def _style_axes(
    ax: plt.Axes,
    title: str,
    xlabel: str,
    ylabel: str,
    rotate_x: bool = True,
) -> None:
    """Apply consistent titles, axis labels, grid, and label rotation."""
    ax.set_title(title, fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.4)
    if rotate_x:
        ax.tick_params(axis="x", rotation=45)


def _plot_line_chart(
    x_values: pd.Series,
    y_values: pd.Series,
    title: str,
    xlabel: str,
    ylabel: str,
    color: str,
) -> plt.Figure:
    """Shared helper to build styled line charts for spending trends."""
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x_values, y_values, marker="o", linewidth=2, color=color)
    _style_axes(ax, title=title, xlabel=xlabel, ylabel=ylabel)
    fig.tight_layout()
    return fig


def plot_category_bar_chart(category_df: pd.DataFrame) -> plt.Figure:
    """Generate a bar chart comparing total spending across categories."""
    title = "Category-Wise Total Expenses"
    if category_df.empty:
        return _create_empty_figure(title)

    fig, ax = plt.subplots(figsize=(8, 4))
    bars = ax.bar(category_df["category"], category_df["total_amount"], color="#4C78A8")
    ax.bar_label(bars, fmt="%.0f", padding=3, fontsize=9)
    _style_axes(ax, title=title, xlabel="Category", ylabel="Amount (₹)")
    fig.tight_layout()
    return fig


def plot_category_pie_chart(category_df: pd.DataFrame) -> plt.Figure:
    """Generate a pie chart showing spending share by category."""
    title = "Expense Share by Category"
    if category_df.empty:
        return _create_empty_figure(title)

    fig, ax = plt.subplots(figsize=(6, 5))
    ax.pie(
        category_df["total_amount"],
        labels=category_df["category"],
        autopct="%1.1f%%",
        startangle=140,
    )
    ax.set_title(title, fontsize=13, fontweight="bold")
    ax.axis("equal")
    fig.tight_layout()
    return fig


def plot_daily_trend_chart(daily_df: pd.DataFrame) -> plt.Figure:
    """Generate a line chart showing daily spending trends."""
    title = "Daily Spending Trend"
    if daily_df.empty:
        return _create_empty_figure(title)

    dates = daily_df["expense_date"]
    if pd.api.types.is_datetime64_any_dtype(dates):
        dates = dates.dt.strftime("%Y-%m-%d")

    return _plot_line_chart(
        x_values=dates,
        y_values=daily_df["total_amount"],
        title=title,
        xlabel="Date",
        ylabel="Amount (₹)",
        color="#F58518",
    )


def plot_monthly_spending_chart(monthly_df: pd.DataFrame) -> plt.Figure:
    """Generate a line chart showing monthly spending totals."""
    title = "Monthly Spending Trend"
    if monthly_df.empty:
        return _create_empty_figure(title)

    return _plot_line_chart(
        x_values=monthly_df["month"],
        y_values=monthly_df["total_amount"],
        title=title,
        xlabel="Month",
        ylabel="Amount (₹)",
        color="#54A24B",
    )
