"""Creates the expense_tracker database and its tables.

Run once before starting the app:   python init_db.py
Add sample data for a demo:         python init_db.py --sample
"""
import re
import sys

import mysql.connector

from config import Config

# columns added after the first version of the table
NEW_COLUMNS = {
    "category": "VARCHAR(30) NOT NULL DEFAULT 'Other' AFTER amount",
    "expense_date": "DATE NULL AFTER category",
    "note": "VARCHAR(255) NULL AFTER expense_date",
}


def run_sql_file(cur, path):
    with open(path, encoding="utf-8") as f:
        sql = f.read()
    if Config.DB_NAME != "expense_tracker":
        sql = re.sub(r"\bexpense_tracker\b", Config.DB_NAME, sql)
    for statement in sql.split(";"):
        if statement.strip():
            cur.execute(statement)


def upgrade_old_table(cur):
    cur.execute(
        "SELECT COLUMN_NAME FROM information_schema.COLUMNS "
        "WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'expenses'",
        (Config.DB_NAME,),
    )
    existing = {row[0] for row in cur.fetchall()}
    for column, definition in NEW_COLUMNS.items():
        if column not in existing:
            cur.execute(f"ALTER TABLE expenses ADD COLUMN {column} {definition}")
            print(f"  added column '{column}'")
    cur.execute(
        "UPDATE expenses SET expense_date = DATE(created_at) WHERE expense_date IS NULL"
    )
    cur.execute("ALTER TABLE expenses MODIFY expense_date DATE NOT NULL")


def main():
    print(f"Connecting to MySQL at {Config.DB_HOST}:{Config.DB_PORT} as {Config.DB_USER} ...")
    try:
        conn = mysql.connector.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
        )
    except mysql.connector.Error as err:
        print(f"Could not connect: {err}")
        print("Check DB_HOST, DB_PORT, DB_USER and DB_PASSWORD in your .env file.")
        sys.exit(1)

    cur = conn.cursor()
    run_sql_file(cur, "schema.sql")
    upgrade_old_table(cur)

    if "--sample" in sys.argv:
        cur.execute("SELECT COUNT(*) FROM expenses")
        if cur.fetchone()[0] == 0:
            run_sql_file(cur, "sample_data.sql")
            print("  sample expenses inserted")
        else:
            print("  table already has data, sample data skipped")

    conn.commit()
    conn.close()
    print(f"Database '{Config.DB_NAME}' is ready.")


if __name__ == "__main__":
    main()
