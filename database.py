import mysql.connector

from config import Config

EXPENSE_COLUMNS = "id, name, amount, category, expense_date, note, created_at"


def get_connection():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
    )


def _clean(row):
    row["amount"] = float(row["amount"])
    return row


def fetch_all_expenses():
    """All expenses in the order they were added (oldest first)."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(f"SELECT {EXPENSE_COLUMNS} FROM expenses ORDER BY id")
        return [_clean(row) for row in cur.fetchall()]
    finally:
        conn.close()


def insert_expense(name, amount, category, expense_date, note):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "INSERT INTO expenses (name, amount, category, expense_date, note) "
            "VALUES (%s, %s, %s, %s, %s)",
            (name, amount, category, expense_date, note),
        )
        conn.commit()
        cur.execute(
            f"SELECT {EXPENSE_COLUMNS} FROM expenses WHERE id = %s",
            (cur.lastrowid,),
        )
        return _clean(cur.fetchone())
    finally:
        conn.close()


def delete_expense(expense_id):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM expenses WHERE id = %s", (expense_id,))
        conn.commit()
    finally:
        conn.close()


def get_setting(key, default=None):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT setting_value FROM settings WHERE setting_key = %s", (key,)
        )
        row = cur.fetchone()
        return row[0] if row else default
    finally:
        conn.close()


def set_setting(key, value):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO settings (setting_key, setting_value) VALUES (%s, %s) "
            "ON DUPLICATE KEY UPDATE setting_value = VALUES(setting_value)",
            (key, str(value)),
        )
        conn.commit()
    finally:
        conn.close()
