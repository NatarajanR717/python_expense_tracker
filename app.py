"""Streamlit web dashboard for the Smart Expense Analyzer."""

import utils.http_session
import utils.transport
import utils.session
from datetime import date
import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.analysis.analyzer import (
    expenses_to_dataframe,
    export_expenses_to_csv,
    filter_expenses,
    get_category_summary,
    get_daily_trend,
    get_monthly_summary,
    get_total_spending,
)
from src.analysis.visualizer import (
    plot_category_bar_chart,
    plot_category_pie_chart,
    plot_daily_trend_chart,
    plot_monthly_spending_chart,
)
from src.models.expense import Expense
from src.services.expense_service import ExpenseService
from src.utils.constants import DATE_FORMAT, EXPENSE_CATEGORIES
from src.utils.helpers import format_currency, parse_date


def _render_add_expense_sidebar(service: ExpenseService) -> None:
    """Render the sidebar form to add a new expense."""
    st.sidebar.header("Add New Expense")
    with st.sidebar.form("add_expense_form", clear_on_submit=True):
        amount = st.number_input("Amount (₹)", min_value=0.01, step=10.0, format="%.2f")
        category = st.selectbox("Category", EXPENSE_CATEGORIES)
        expense_date = st.date_input("Date", value=date.today())
        description = st.text_input("Description", placeholder="e.g., Lunch, Metro, WiFi")
        submitted = st.form_submit_button("Add Expense", use_container_width=True)

        if submitted:
            try:
                service.add_expense(
                    amount=float(amount),
                    category=category,
                    expense_date=expense_date.strftime(DATE_FORMAT),
                    description=description,
                )
                st.sidebar.success("Expense added successfully!")
                st.rerun()
            except ValueError as err:
                st.sidebar.error(str(err))


def _render_filters(df: pd.DataFrame) -> tuple[str, str]:
    """Render category and month filter dropdowns."""
    st.sidebar.divider()
    st.sidebar.header("Filters")

    categories = ["All"] + list(EXPENSE_CATEGORIES)
    selected_category = st.sidebar.selectbox("Filter by Category", categories)

    months = ["All"]
    if not df.empty and "month" in df.columns:
        unique_months = sorted(df["month"].dropna().unique().tolist(), reverse=True)
        months.extend(unique_months)
    selected_month = st.sidebar.selectbox("Filter by Month", months)

    return selected_category, selected_month


def _render_kpis(filtered_df: pd.DataFrame, monthly_df: pd.DataFrame) -> None:
    """Display summary KPI metrics at the top of the dashboard."""
    total_spent = get_total_spending(filtered_df)
    total_count = len(filtered_df)
    avg_expense = round(total_spent / total_count, 2) if total_count > 0 else 0.0

    current_month_key = date.today().strftime("%Y-%m")
    current_month_spent = 0.0
    if not monthly_df.empty:
        match = monthly_df[monthly_df["month"] == current_month_key]
        if not match.empty:
            current_month_spent = float(match["total_amount"].iloc[0])

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Expenses", format_currency(total_spent))
    col2.metric(f"This Month ({current_month_key})", format_currency(current_month_spent))
    col3.metric("Transactions", str(total_count))
    col4.metric("Average Expense", format_currency(avg_expense))


def _render_figure(fig: plt.Figure) -> None:
    """Display a Matplotlib figure in Streamlit and close it to free memory."""
    st.pyplot(fig)
    plt.close(fig)


def _render_charts_tab(filtered_df: pd.DataFrame) -> None:
    """Render category and time-trend charts and summary tables."""
    category_df = get_category_summary(filtered_df)
    daily_df = get_daily_trend(filtered_df)
    monthly_df = get_monthly_summary(filtered_df)

    col1, col2 = st.columns(2)
    with col1:
        _render_figure(plot_category_bar_chart(category_df))
    with col2:
        _render_figure(plot_category_pie_chart(category_df))

    col3, col4 = st.columns(2)
    with col3:
        _render_figure(plot_daily_trend_chart(daily_df))
    with col4:
        _render_figure(plot_monthly_spending_chart(monthly_df))

    if not category_df.empty:
        st.subheader("Category Breakdown")
        st.dataframe(category_df, use_container_width=True, hide_index=True)


def _render_records_and_export_tab(filtered_df: pd.DataFrame) -> None:
    """Display filtered expense records and a CSV download button."""
    if filtered_df.empty:
        st.info("No expenses found. Add one from the sidebar!")
        return

    display_df = filtered_df.copy()
    if pd.api.types.is_datetime64_any_dtype(display_df["expense_date"]):
        display_df["expense_date"] = display_df["expense_date"].dt.strftime(DATE_FORMAT)

    st.dataframe(
        display_df[["expense_id", "expense_date", "category", "amount", "description"]],
        use_container_width=True,
        hide_index=True,
    )

    csv_data = export_expenses_to_csv(filtered_df)
    st.download_button(
        label="Export Report as CSV",
        data=csv_data,
        file_name="expense_report.csv",
        mime="text/csv",
    )


def _render_manage_tab(service: ExpenseService, expenses: list[Expense]) -> None:
    """Render controls to edit or delete an existing expense."""
    if not expenses:
        st.info("No expenses available to edit or delete.")
        return

    expense_map = {
        f"#{exp.expense_id} | {exp.expense_date} | {exp.category} | {format_currency(exp.amount)}": exp
        for exp in expenses
    }
    selected_label = st.selectbox("Select an expense", list(expense_map.keys()))
    selected = expense_map[selected_label]

    with st.form("edit_expense_form"):
        new_amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=float(selected.amount),
            step=10.0,
            format="%.2f",
        )
        cat_index = EXPENSE_CATEGORIES.index(selected.category)
        new_category = st.selectbox("Category", EXPENSE_CATEGORIES, index=cat_index)
        new_date = st.date_input("Date", value=parse_date(selected.expense_date))
        new_description = st.text_input("Description", value=selected.description)

        col1, col2 = st.columns(2)
        update_clicked = col1.form_submit_button("Update Expense", use_container_width=True)
        delete_clicked = col2.form_submit_button("Delete Expense", use_container_width=True)

        if update_clicked and selected.expense_id is not None:
            try:
                service.update_expense(
                    expense_id=selected.expense_id,
                    amount=float(new_amount),
                    category=new_category,
                    expense_date=new_date.strftime(DATE_FORMAT),
                    description=new_description,
                )
                st.success("Expense updated!")
                st.rerun()
            except ValueError as err:
                st.error(str(err))

        if delete_clicked and selected.expense_id is not None:
            try:
                service.delete_expense(selected.expense_id)
                st.success("Expense deleted!")
                st.rerun()
            except ValueError as err:
                st.error(str(err))


def main() -> None:
    """Run the Smart Expense Analyzer Streamlit application."""
    st.set_page_config(page_title="Smart Expense Analyzer", page_icon="💰", layout="wide")
    st.title("💰 Smart Expense Analyzer")

    service = ExpenseService()
    _render_add_expense_sidebar(service)

    expenses = service.get_all_expenses()
    full_df = expenses_to_dataframe(expenses)
    selected_category, selected_month = _render_filters(full_df)
    filtered_df = filter_expenses(full_df, category=selected_category, month=selected_month)
    monthly_df = get_monthly_summary(full_df)

    _render_kpis(filtered_df, monthly_df)
    st.divider()

    tab1, tab2, tab3 = st.tabs(["📊 Analytics & Charts", "📋 Records & Export", "✏️ Edit / Delete"])
    with tab1:
        _render_charts_tab(filtered_df)
    with tab2:
        _render_records_and_export_tab(filtered_df)
    with tab3:
        _render_manage_tab(service, expenses)


if __name__ == "__main__":
    main()
