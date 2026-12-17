import mysql.connector

from config import Config


def get_connection():
    return mysql.connector.connect(
        host=Config.DB_HOST,
        port=Config.DB_PORT,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME,
    )


def fetch_all_expenses():
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT id, name, amount, created_at FROM expenses ORDER BY id"
        )
        rows = cur.fetchall()
        for row in rows:
            row["amount"] = float(row["amount"])
        return rows
    finally:
        conn.close()


def insert_expense(name, amount):
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "INSERT INTO expenses (name, amount) VALUES (%s, %s)",
            (name, amount),
        )
        conn.commit()
        cur.execute(
            "SELECT id, name, amount, created_at FROM expenses WHERE id = %s",
            (cur.lastrowid,),
        )
        row = cur.fetchone()
        row["amount"] = float(row["amount"])
        return row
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
