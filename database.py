"""SQLite database operations for the Personal Expense Tracker."""

import math
import sqlite3
from contextlib import contextmanager
from datetime import date
from pathlib import Path
from typing import Iterator, Optional

DATABASE_PATH = Path(__file__).resolve().parent / "expenses.db"


@contextmanager
def _connection(db_path: Path) -> Iterator[sqlite3.Connection]:
    """Open and reliably close a database connection."""
    connection = sqlite3.connect(str(db_path))
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def initialize_database(db_path: Path = DATABASE_PATH) -> None:
    """Create the database file and expenses table if they do not exist."""
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    with _connection(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS expenses (
                expense_id INTEGER PRIMARY KEY AUTOINCREMENT,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                amount REAL NOT NULL,
                expense_date DATE NOT NULL
            )
            """
        )


def add_expense(
    description: str,
    category: str,
    amount: float,
    expense_date: date,
    db_path: Path = DATABASE_PATH,
) -> int:
    """Validate and save an expense, returning its generated ID."""
    if not isinstance(description, str) or not description.strip():
        raise ValueError("Please enter a description.")
    if not isinstance(category, str) or not category.strip():
        raise ValueError("Please select a category.")
    if (
        isinstance(amount, bool)
        or not isinstance(amount, (int, float))
        or not math.isfinite(amount)
        or amount <= 0
    ):
        raise ValueError("Amount must be a number greater than zero.")
    if not isinstance(expense_date, date):
        raise ValueError("Please select a valid expense date.")

    with _connection(Path(db_path)) as connection:
        cursor = connection.execute(
            """
            INSERT INTO expenses (description, category, amount, expense_date)
            VALUES (?, ?, ?, ?)
            """,
            (
                description.strip(),
                category.strip(),
                amount,
                expense_date.isoformat(),
            ),
        )
        return int(cursor.lastrowid)


def get_expenses(
    db_path: Path = DATABASE_PATH,
    search: str = "",
    category: Optional[str] = None,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> list:
    """Return matching expenses, ordered by date and then ID, newest first."""
    conditions = []
    parameters = []

    if search.strip():
        conditions.append("instr(lower(description), lower(?)) > 0")
        parameters.append(search.strip())
    if category is not None:
        conditions.append("category = ?")
        parameters.append(category)
    if start_date is not None:
        conditions.append("expense_date >= ?")
        parameters.append(start_date.isoformat())
    if end_date is not None:
        conditions.append("expense_date <= ?")
        parameters.append(end_date.isoformat())

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    with _connection(Path(db_path)) as connection:
        rows = connection.execute(
            f"""
            SELECT expense_id, description, category, amount, expense_date
            FROM expenses
            {where_clause}
            ORDER BY expense_date DESC, expense_id DESC
            """,
            parameters,
        ).fetchall()
    return [dict(row) for row in rows]


def get_total_spent(db_path: Path = DATABASE_PATH) -> float:
    """Return the sum of all expense amounts, or zero for an empty table."""
    with _connection(Path(db_path)) as connection:
        row = connection.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total_spent FROM expenses"
        ).fetchone()
    return float(row["total_spent"])


def get_category_totals(db_path: Path = DATABASE_PATH) -> list:
    """Return category totals ordered from highest to lowest spending."""
    with _connection(Path(db_path)) as connection:
        rows = connection.execute(
            """
            SELECT category, SUM(amount) AS total_spent
            FROM expenses
            GROUP BY category
            ORDER BY total_spent DESC, category ASC
            """
        ).fetchall()
    return [dict(row) for row in rows]


def get_highest_spending_category(db_path: Path = DATABASE_PATH) -> Optional[dict]:
    """Return the highest-spending category, or None when there are no expenses."""
    with _connection(Path(db_path)) as connection:
        row = connection.execute(
            """
            SELECT category, SUM(amount) AS total_spent
            FROM expenses
            GROUP BY category
            ORDER BY total_spent DESC, category ASC
            LIMIT 1
            """
        ).fetchone()
    return dict(row) if row is not None else None
