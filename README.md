🚀 Live Demo
Try expensetracker-https://cli-expense-tracker-1.onrender.com


# Ledgerly — Personal Finance Manager

A Flask and SQLite personal finance dashboard built on top of the original Expense Tracker CLI. The browser app provides transaction management, live summaries, reports and downloadable CSV files. The CSV-based CLI remains available through `main.py`.

## Features

- Responsive dashboard with balance, income, expenses and transaction totals
- Analytics page with monthly cash flow, category distribution and spending trend charts (Chart.js)
- Create, edit and delete income and expense transactions
- Category dropdowns, descriptions, date selection and validation
- Search and filter by type, category and date range
- Monthly income, expense, balance and category reports
- CSV export of all matching transactions or a selected month
- Light and dark appearance, saved in the browser
- SQLite storage and parameterized database queries
- Original CLI and CSV workflow preserved

## Technology

Python 3.10+, Flask, SQLite, HTML, CSS, JavaScript and Chart.js. Google Fonts, Font Awesome and Chart.js are loaded from their public CDNs in the browser.

## Run in VS Code (Windows)

1. Open this project folder in VS Code and open **Terminal → New Terminal**.
2. Create an environment if needed: `py -m venv .venv`
3. Activate it in PowerShell: `\.venv\Scripts\Activate.ps1`
4. Install dependencies: `python -m pip install -r requirements.txt`
5. Start the web app: `python app.py`
6. Open `http://127.0.0.1:5000` in your browser.

SQLite initializes automatically in `expenses.db`. To use the original CLI instead, run `python main.py`; the CLI continues to store its own data in `expenses.csv`.

## Project structure

```text
app.py                  Flask routes, validation and reports
database/db.py          SQLite connection, schema and query helpers
main.py                 Original CLI entry point
expense_manager.py      Original CLI transaction functions
report_manager.py       Original CLI reports and CSV export
file_handler.py         Original CLI CSV persistence
templates/              Shared layout, dashboard, transactions, analytics and reports
static/css/style.css    Responsive interface and themes
static/js/script.js     Form, modal, filter and theme interactions
static/js/charts.js     Chart.js visualizations
expenses.db             Local SQLite data (created/updated at runtime)
```

## Screenshots

Add screenshots of the dashboard, transaction list and reports here after running the app.

## Deployment (Render)

1. Create a Python web service connected to your GitHub repository.
2. Set the build command to `pip install -r requirements.txt`.
3. Set the start command to `gunicorn app:app`.
4. Add a persistent disk and set `FINANCE_DATABASE` to a file path on that disk if transaction data must survive service restarts. Without persistent storage, SQLite data on a hosted instance may be lost when the instance is replaced.
5. Set a long random `SECRET_KEY` environment variable. Keep debug mode off.

The app accepts `FINANCE_DATABASE` as a SQLite file path. See the Render documentation for persistent disk availability by plan and region. Do not commit the database or secrets.

## Notes

The dashboard uses the existing `expenses.db` file, adding the `description` and `created_at` fields when upgrading the previous web schema. Existing transaction records remain available. The original CLI CSV files remain separate from the web database.
