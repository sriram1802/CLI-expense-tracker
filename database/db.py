"""SQLite access and schema setup for the web finance manager."""
from pathlib import Path
import os
import sqlite3
from contextlib import contextmanager

ROOT = Path(__file__).resolve().parent.parent
DATABASE = Path(os.environ.get("FINANCE_DATABASE", ROOT / "expenses.db"))


@contextmanager
def connect():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with connect() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('Income', 'Expense')),
            category TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            amount REAL NOT NULL CHECK(amount > 0),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")
        columns = {row[1] for row in conn.execute("PRAGMA table_info(transactions)")}
        if "description" not in columns:
            conn.execute("ALTER TABLE transactions ADD COLUMN description TEXT NOT NULL DEFAULT ''")
        if "created_at" not in columns:
            conn.execute("ALTER TABLE transactions ADD COLUMN created_at TEXT NOT NULL DEFAULT ''")


def list_transactions(filters=None):
    filters = filters or {}
    clauses, values = [], []
    for key, expression in (("type", "type = ?"), ("category", "category = ?"),
                            ("start", "date >= ?"), ("end", "date <= ?")):
        if filters.get(key):
            clauses.append(expression)
            values.append(filters[key])
    if filters.get("q"):
        clauses.append("(category LIKE ? OR description LIKE ?)")
        term = f"%{filters['q']}%"
        values.extend((term, term))
    sql = "SELECT * FROM transactions" + (" WHERE " + " AND ".join(clauses) if clauses else "") + " ORDER BY date DESC, id DESC"
    with connect() as conn:
        return conn.execute(sql, values).fetchall()

