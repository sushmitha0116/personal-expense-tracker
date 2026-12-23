"""Streamlit interface for the Personal Expense Tracker."""

import sqlite3

import streamlit as st

from database import (
    add_expense,
    get_category_totals,
    get_expenses,
    get_highest_spending_category,
    get_total_spent,
    initialize_database,
)

CATEGORIES = [
    "Food",
    "Transportation",
    "Education",
    "Shopping",
    "Entertainment",
    "Health",
    "Other",
]


def show_add_expense() -> None:
    """Render the form used to save an expense."""
    st.header("Add Expense")

    with st.form("add_expense_form", clear_on_submit=True):
        description = st.text_input("Description")
        category = st.selectbox("Category", CATEGORIES)
        amount = st.number_input(
            "Amount (₹)",
            min_value=0.01,
            value=0.01,
            step=0.01,
            format="%.2f",
        )
        expense_date = st.date_input("Expense date")
        submitted = st.form_submit_button("Add Expense")

    if submitted:
        try:
            add_expense(description, category, amount, expense_date)
        except ValueError as error:
            st.error(str(error))
        except sqlite3.Error as error:
            st.error(f"Could not save the expense: {error}")
        else:
            st.success("Expense added successfully.")


def show_expenses() -> None:
    """Display saved expenses, newest first."""
    st.header("View Expenses")
    expenses = get_expenses()

    if not expenses:
        st.info("No expenses yet. Add your first expense to get started.")
        return

    st.dataframe(
        expenses,
        column_config={
            "expense_id": "Expense ID",
            "description": "Description",
            "category": "Category",
            "amount": st.column_config.NumberColumn("Amount (₹)", format="₹%.2f"),
            "expense_date": "Date",
        },
        hide_index=True,
    )


def show_dashboard() -> None:
    """Display database-backed spending summaries and category totals."""
    st.header("Dashboard")
    total_spent = get_total_spent()
    highest_category = get_highest_spending_category()
    category_totals = get_category_totals()

    metric_columns = st.columns(2)
    metric_columns[0].metric("Total spent", f"₹{total_spent:,.2f}")
    metric_columns[1].metric(
        "Highest-spending category",
        highest_category["category"] if highest_category else "No expenses yet",
        (
            f"₹{highest_category['total_spent']:,.2f}"
            if highest_category
            else None
        ),
    )

    st.subheader("Category-wise spending")
    if not category_totals:
        st.info("Add an expense to see your spending breakdown.")
        return

    st.dataframe(
        category_totals,
        column_config={
            "category": "Category",
            "total_spent": st.column_config.NumberColumn(
                "Total spent (₹)", format="₹%.2f"
            ),
        },
        hide_index=True,
    )
    st.bar_chart(
        category_totals,
        x="category",
        y="total_spent",
    )


def main() -> None:
    """Initialize storage and run the selected application section."""
    st.set_page_config(page_title="Personal Expense Tracker", page_icon="💰")
    st.title("Personal Expense Tracker")
    st.write("Record your daily spending and understand where your allowance goes.")

    try:
        initialize_database()
    except (OSError, sqlite3.Error) as error:
        st.error(f"Could not initialize the expense database: {error}")
        st.stop()

    page = st.sidebar.radio(
        "Navigate",
        ["Dashboard", "Add Expense", "View Expenses"],
    )

    try:
        if page == "Add Expense":
            show_add_expense()
        elif page == "View Expenses":
            show_expenses()
        else:
            show_dashboard()
    except sqlite3.Error as error:
        st.error(f"Could not load expense data: {error}")


if __name__ == "__main__":
    main()
