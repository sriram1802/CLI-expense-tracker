"""Flask application for the SQLite-backed Ledgerly finance dashboard."""
import calendar
import csv
import io
import json
import os
import sqlite3
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from flask import Flask, Response, flash, redirect, render_template, request, url_for

from database.db import connect, init_db, list_transactions

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or os.urandom(32)
app.config["MAX_CONTENT_LENGTH"] = 1 * 1024 * 1024

INCOME_CATEGORIES = ("Salary", "Freelance", "Business", "Investment", "Other")
EXPENSE_CATEGORIES = (
    "Food", "Travel", "Shopping", "Education", "Healthcare", "Bills",
    "Entertainment", "Other",
)


def filters_from_request(include_search=True):
    keys = ("q", "type", "category", "start", "end") if include_search else ("start", "end")
    return {key: request.args.get(key, "").strip() for key in keys}


def valid_transaction(form):
    raw_date = (form.get("date") or "").strip()
    kind = (form.get("type") or "").strip()
    category = (form.get("category") or "").strip()
    description = (form.get("description") or "").strip()
    try:
        parsed_date = date.fromisoformat(raw_date)
        amount = Decimal((form.get("amount") or "").strip())
    except (ValueError, InvalidOperation):
        raise ValueError("Enter a valid date and amount.") from None

    allowed_categories = INCOME_CATEGORIES if kind == "Income" else EXPENSE_CATEGORIES if kind == "Expense" else ()
    if not allowed_categories:
        raise ValueError("Choose Income or Expense.")
    if category not in allowed_categories:
        raise ValueError("Choose a category from the list for this transaction type.")
    if not amount.is_finite() or amount <= 0 or amount > Decimal("999999999999.99"):
        raise ValueError("Amount must be greater than zero and within the supported limit.")
    if len(description) > 240:
        raise ValueError("Description must be 240 characters or fewer.")
    return parsed_date.isoformat(), kind, category, description, float(amount)


def analytics_data(filters=None, months_limit=12):
    """Return chart series and totals calculated from saved transactions."""
    filters = filters or {}
    conditions = []
    parameters = []
    for key, operator in (("start", ">="), ("end", "<=")):
        if filters.get(key):
            conditions.append(f"date {operator} ?")
            parameters.append(filters[key])
    where = " WHERE " + " AND ".join(conditions) if conditions else ""

    with connect() as conn:
        totals = conn.execute(
            "SELECT type, COALESCE(SUM(amount), 0) AS total "
            "FROM transactions" + where + " GROUP BY type",
            parameters,
        ).fetchall()
        categories = conn.execute(
            "SELECT category, SUM(amount) AS total FROM transactions "
            "WHERE type = 'Expense'"
            + (" AND " + " AND ".join(conditions) if conditions else "")
            + " GROUP BY category ORDER BY total DESC",
            parameters,
        ).fetchall()
        monthly = conn.execute(
            "SELECT substr(date, 1, 7) AS month, "
            "SUM(CASE WHEN type = 'Income' THEN amount ELSE 0 END) AS income, "
            "SUM(CASE WHEN type = 'Expense' THEN amount ELSE 0 END) AS expenses "
            "FROM transactions" + where + " GROUP BY substr(date, 1, 7) ORDER BY month DESC LIMIT ?",
            [*parameters, months_limit],
        ).fetchall()

    totals_by_type = {row["type"]: row["total"] for row in totals}
    monthly = list(reversed(monthly))
    return {
        "income": totals_by_type.get("Income", 0),
        "expenses": totals_by_type.get("Expense", 0),
        "categories": categories,
        "monthly": monthly,
        "transactions": list_transactions(filters),
    }


def chart_payload(data):
    return {
        "months": [row["month"] for row in data["monthly"]],
        "income": [row["income"] for row in data["monthly"]],
        "expenses": [row["expenses"] for row in data["monthly"]],
        "categories": [row["category"] for row in data["categories"]],
        "categoryValues": [row["total"] for row in data["categories"]],
    }


@app.context_processor
def shared_template_values():
    categories = list(dict.fromkeys((*INCOME_CATEGORIES, *EXPENSE_CATEGORIES)))
    return {
        "income_categories": INCOME_CATEGORIES,
        "expense_categories": EXPENSE_CATEGORIES,
        "all_categories": categories,
        "today_label": date.today().strftime("%A, %d %B %Y"),
        "current_year": date.today().year,
    }


@app.template_filter("datefmt")
def format_date(value):
    try:
        return date.fromisoformat(value).strftime("%d %b %Y")
    except (TypeError, ValueError):
        return value


@app.route("/")
def index():
    filters = filters_from_request(include_search=False)
    data = analytics_data(filters)
    return render_template(
        "index.html",
        active="dashboard",
        transactions=data["transactions"][:6],
        income=data["income"],
        expenses=data["expenses"],
        balance=data["income"] - data["expenses"],
        count=len(data["transactions"]),
        filters=filters,
        chart_data=chart_payload(data),
    )


@app.route("/transactions")
def transactions_page():
    filters = filters_from_request()
    return render_template(
        "transactions.html", active="transactions",
        transactions=list_transactions(filters), filters=filters,
    )


def safe_return_url(default_endpoint):
    referrer = request.referrer or ""
    if referrer.startswith(request.host_url):
        return referrer
    return url_for(default_endpoint)


@app.route("/transactions/add", methods=["POST"])
def add_transaction():
    try:
        values = valid_transaction(request.form)
        with connect() as conn:
            conn.execute(
                "INSERT INTO transactions(date, type, category, description, amount) "
                "VALUES (?, ?, ?, ?, ?)", values,
            )
        flash("Transaction added.", "success")
    except ValueError as exc:
        flash(str(exc), "error")
    except sqlite3.Error:
        app.logger.exception("Could not add transaction")
        flash("The transaction could not be saved. Please try again.", "error")
    return redirect(safe_return_url("index"))


@app.route("/transactions/<int:transaction_id>/edit", methods=["POST"])
def edit_transaction(transaction_id):
    try:
        values = valid_transaction(request.form)
        with connect() as conn:
            result = conn.execute(
                "UPDATE transactions SET date=?, type=?, category=?, description=?, amount=? WHERE id=?",
                (*values, transaction_id),
            )
        if result.rowcount:
            flash("Transaction updated.", "success")
        else:
            flash("Transaction not found.", "error")
    except ValueError as exc:
        flash(str(exc), "error")
    except sqlite3.Error:
        app.logger.exception("Could not update transaction")
        flash("The transaction could not be updated. Please try again.", "error")
    return redirect(url_for("transactions_page"))


@app.route("/transactions/<int:transaction_id>/delete", methods=["POST"])
def delete_transaction(transaction_id):
    try:
        with connect() as conn:
            result = conn.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
        if result.rowcount:
            flash("Transaction deleted.", "success")
        else:
            flash("Transaction not found.", "error")
    except sqlite3.Error:
        app.logger.exception("Could not delete transaction")
        flash("The transaction could not be deleted. Please try again.", "error")
    return redirect(safe_return_url("transactions_page"))


@app.route("/analytics")
def analytics():
    filters = filters_from_request(include_search=False)
    data = analytics_data(filters)
    return render_template(
        "analytics.html", active="analytics", filters=filters,
        income=data["income"], expenses=data["expenses"],
        balance=data["income"] - data["expenses"],
        chart_data=chart_payload(data),
    )


@app.route("/reports")
def reports():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    try:
        month_date = datetime.strptime(month, "%Y-%m").date()
        month = month_date.strftime("%Y-%m")
    except ValueError:
        month_date = date.today().replace(day=1)
        month = month_date.strftime("%Y-%m")
    first_day = month_date.replace(day=1).isoformat()
    last_day = month_date.replace(day=calendar.monthrange(month_date.year, month_date.month)[1]).isoformat()
    transactions = list_transactions({"start": first_day, "end": last_day})
    income = sum(row["amount"] for row in transactions if row["type"] == "Income")
    expenses = sum(row["amount"] for row in transactions if row["type"] == "Expense")
    categories = {}
    for row in transactions:
        if row["type"] == "Expense":
            categories[row["category"]] = categories.get(row["category"], 0) + row["amount"]
    return render_template(
        "reports.html", active="reports", month=month, transactions=transactions,
        income=income, expenses=expenses, balance=income - expenses,
        categories=sorted(categories.items(), key=lambda item: -item[1]),
        export_start=first_day, export_end=last_day,
    )


@app.route("/reports/export.csv")
def export_csv():
    filters = filters_from_request()
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(("Date", "Type", "Category", "Description", "Amount (INR)"))
    for row in list_transactions(filters):
        description = row["description"] or ""
        if description.startswith(("=", "+", "-", "@", "\t", "\r")):
            description = "'" + description
        writer.writerow((row["date"], row["type"], row["category"], description, f"{row['amount']:.2f}"))
    return Response(
        "\ufeff" + output.getvalue(), mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": "attachment; filename=finance-transactions.csv"},
    )


@app.errorhandler(404)
def not_found(_error):
    return render_template("error.html", active=""), 404


init_db()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
