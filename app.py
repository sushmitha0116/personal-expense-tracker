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


def apply_styles() -> None:
    """Apply a small set of custom styles to Streamlit components."""
    st.markdown(
        """
        <style>
        .stApp {
            background: linear-gradient(180deg, #f7f9fc 0%, #edf4f6 100%);
        }
        h1, h2, h3 {
            color: #172b4d;
        }
        section[data-testid="stSidebar"] {
            background: #12243a;
        }
        section[data-testid="stSidebar"] * {
            color: #f4f7fb;
        }
        div[data-testid="stMetric"] {
            background: #ffffff;
            border: 1px solid #e3eaf0;
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 5px 16px rgba(27, 55, 79, 0.06);
        }
        div.stButton > button, div.stFormSubmitButton > button {
            border: 0;
            border-radius: 10px;
            background: #087f8c;
            color: #ffffff;
            font-weight: 600;
        }
        div.stButton > button:hover, div.stFormSubmitButton > button:hover {
            background: #066873;
            color: #ffffff;
            border: 0;
        }
        div[data-testid="stDataFrame"] {
            border: 1px solid #e3eaf0;
            border-radius: 12px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_add_expense() -> None:
    """Render the form used to save an expense."""
    st.header("Add Expense")
    st.caption("A few details are all you need to keep track of a purchase.")

    with st.form("add_expense_form", clear_on_submit=True):
        description = st.text_input(
            "Description",
            placeholder="For example: lunch, bus fare, or notebooks",
        )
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
    """Filter and display saved expenses, newest first."""
    st.header("View Expenses")
    st.caption("Search by description or narrow the list by category and date.")

    search_column, category_column = st.columns(2)
    search = search_column.text_input(
        "Search description",
        placeholder="Try “lunch” or “bus fare”",
    )
    selected_category = category_column.selectbox(
        "Category",
        ["All categories"] + CATEGORIES,
    )

    start_column, end_column = st.columns(2)
    start_date = start_column.date_input("From date", value=None)
    end_date = end_column.date_input("To date", value=None)

    if start_date and end_date and start_date > end_date:
        st.error("The start date must be on or before the end date.")
        return

    expenses = get_expenses(
        search=search,
        category=(
            selected_category if selected_category != "All categories" else None
        ),
        start_date=start_date,
        end_date=end_date,
    )

    if not expenses:
        st.info("No expenses match these filters. Try changing them or add an expense.")
        return

    st.caption(f"Showing {len(expenses)} expense(s)")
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
    st.caption("Your spending at a glance. Every number comes from your saved expenses.")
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
    apply_styles()
    st.title("Personal Expense Tracker")
    st.write("A simple, friendly way to see where your allowance goes.")

    st.sidebar.markdown("## 💸 Spend smart")
    st.sidebar.caption("Track a little today. Understand more tomorrow.")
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
