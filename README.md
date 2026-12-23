# Personal Expense Tracker

A beginner-friendly Streamlit application for students to record daily expenses and understand how they use their monthly allowance. Expense data and dashboard summaries are stored in and calculated from SQLite.

## Problem statement

Students often spend a monthly allowance on many small purchases and may not know how much they have spent or which categories account for most of it. This application provides a simple way to record expenses and review those totals.

## Objectives

- Record daily expenses in one place.
- Review saved expenses in date order.
- Understand total spending and spending by category.
- Practice Python, Streamlit, SQLite, testing, virtual environments, and Git.

## Technologies used

- Python
- Streamlit
- SQLite (Python's built-in `sqlite3` module)
- `venv` for an isolated Python environment
- Git and GitHub for version control and hosting

## Functional requirements

1. **Add an expense:** enter a description, category, positive amount, and date. Blank descriptions/categories and non-positive amounts are rejected.
2. **View expenses:** see expense ID, description, category, amount, and date, with the newest dates first.
3. **Total spending:** see the sum of saved expense amounts in rupees.
4. **Highest-spending category:** see which saved category has the largest total.
5. **Category breakdown:** view a table and bar chart of totals for each category.

Suggested categories are Food, Transportation, Education, Shopping, Entertainment, Health, and Other.

## Database structure

The application creates `expenses.db` and its `expenses` table the first time it starts.

| Column | SQLite type | Purpose |
| --- | --- | --- |
| `expense_id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique ID for each expense |
| `description` | `TEXT NOT NULL` | Short description of the expense |
| `category` | `TEXT NOT NULL` | Expense category |
| `amount` | `REAL NOT NULL` | Expense amount |
| `expense_date` | `DATE NOT NULL` | Date the expense occurred |

Database reads and writes are kept in `database.py`; SQL values are passed as parameters. Dashboard totals are calculated from saved SQLite records, not sample data.

## Project folder structure

```text
personal_expense_tracker/
├── app.py
├── database.py
├── requirements.txt
├── README.md
├── .gitignore
├── test_database.py
└── expenses.db           # Created automatically; excluded from Git
```

The local database is intentionally ignored by Git so personal expense information is not uploaded. It will be created automatically when the app runs.

## Installation and virtual environment setup

Open a terminal in the project folder.

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, use Command Prompt instead:

```bat
venv\Scripts\activate.bat
```

### macOS/Linux

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Run the application

With the virtual environment activated, run:

```bash
streamlit run app.py
```

Streamlit will print a local URL to open in your browser. Use the sidebar to switch between Dashboard, Add Expense, and View Expenses.

## Testing

The focused tests use temporary SQLite databases and do not touch the application's `expenses.db`.

```bash
python -m unittest -v
```

The tests cover valid expense insertion, blank description and category rejection, invalid dates, zero and negative amounts, newest-first records, total and category calculations, highest-category selection, and an empty database.

## Expected output

- On an empty database, the app displays a friendly message, a total of `₹0.00`, and no highest-spending category.
- After expenses are added, the View Expenses section shows the saved rows, newest date first.
- The dashboard total equals the sum of saved expense amounts. It shows the category with the largest combined spend, plus per-category totals and a bar chart.
- Invalid form values show an error instead of being saved; a valid submission shows a success message.

## Screenshots

Add screenshots of the running application here before submitting:

- `screenshots/dashboard.png` — dashboard and category spending chart
- `screenshots/add-expense.png` — add expense form
- `screenshots/view-expenses.png` — saved expense table

## Git and GitHub

Initialize and inspect the local repository:

```bash
git init
git status
git branch
```

When you are ready to create the initial local commit:

```bash
git add .
git commit -m "Initial commit - Personal Expense Tracker"
git branch -M main
```

Create an empty repository on GitHub yourself, then replace the placeholder below with its actual URL:

```bash
git remote add origin YOUR_GITHUB_REPOSITORY_URL
git push -u origin main
```

Do not share `expenses.db`, virtual environments, or Streamlit secrets. The `.gitignore` excludes these local files. Review `git status` before committing and before pushing.

## Conclusion

This project provides a small working example of separating a Streamlit user interface from SQLite operations. It records real expenses, validates input, and uses SQL queries to produce useful spending summaries.
