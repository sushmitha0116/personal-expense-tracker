"""Focused tests for SQLite expense operations."""

import tempfile
import unittest
from datetime import date
from pathlib import Path

from database import (
    add_expense,
    get_category_totals,
    get_expenses,
    get_highest_spending_category,
    get_total_spent,
    initialize_database,
)


class ExpenseDatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temporary_directory.name) / "test_expenses.db"
        initialize_database(self.db_path)

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_empty_database_returns_empty_summaries(self) -> None:
        self.assertEqual(get_expenses(self.db_path), [])
        self.assertEqual(get_total_spent(self.db_path), 0.0)
        self.assertEqual(get_category_totals(self.db_path), [])
        self.assertIsNone(get_highest_spending_category(self.db_path))

    def test_add_and_read_valid_expense(self) -> None:
        expense_id = add_expense(
            "Lunch", "Food", 120.50, date(2026, 12, 20), self.db_path
        )

        self.assertEqual(expense_id, 1)
        self.assertEqual(
            get_expenses(self.db_path),
            [
                {
                    "expense_id": 1,
                    "description": "Lunch",
                    "category": "Food",
                    "amount": 120.5,
                    "expense_date": "2026-12-20",
                }
            ],
        )

    def test_expense_search_category_and_date_filters(self) -> None:
        add_expense("Lunch near campus", "Food", 120, date(2026, 12, 20), self.db_path)
        add_expense(
            "Bus fare", "Transportation", 30, date(2026, 12, 21), self.db_path
        )
        add_expense("Dinner", "Food", 180, date(2026, 12, 22), self.db_path)

        results = get_expenses(
            self.db_path,
            search="LUNCH",
            category="Food",
            start_date=date(2026, 12, 20),
            end_date=date(2026, 12, 21),
        )

        self.assertEqual([row["description"] for row in results], ["Lunch near campus"])

    def test_rejects_empty_description_and_non_positive_amounts(self) -> None:
        with self.assertRaisesRegex(ValueError, "description"):
            add_expense("  ", "Food", 10, date.today(), self.db_path)

        with self.assertRaisesRegex(ValueError, "category"):
            add_expense("Bus fare", "  ", 10, date.today(), self.db_path)

        with self.assertRaisesRegex(ValueError, "valid expense date"):
            add_expense("Bus fare", "Transportation", 10, "not-a-date", self.db_path)

        for invalid_amount in (0, -1):
            with self.subTest(amount=invalid_amount):
                with self.assertRaisesRegex(ValueError, "greater than zero"):
                    add_expense(
                        "Bus fare",
                        "Transportation",
                        invalid_amount,
                        date.today(),
                        self.db_path,
                    )

    def test_totals_and_highest_category_use_saved_records(self) -> None:
        add_expense("Lunch", "Food", 100, date(2026, 12, 20), self.db_path)
        add_expense("Dinner", "Food", 50, date(2026, 12, 21), self.db_path)
        add_expense(
            "Books", "Education", 200, date(2026, 12, 19), self.db_path
        )

        self.assertEqual(get_total_spent(self.db_path), 350.0)
        self.assertEqual(
            get_category_totals(self.db_path),
            [
                {"category": "Education", "total_spent": 200.0},
                {"category": "Food", "total_spent": 150.0},
            ],
        )
        self.assertEqual(
            get_highest_spending_category(self.db_path),
            {"category": "Education", "total_spent": 200.0},
        )
        self.assertEqual(
            [expense["description"] for expense in get_expenses(self.db_path)],
            ["Dinner", "Lunch", "Books"],
        )


if __name__ == "__main__":
    unittest.main()
