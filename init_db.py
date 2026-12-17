"""Creates the expense_tracker database and the expenses table.

Run once before starting the app:  python init_db.py
"""
import re
import sys

import mysql.connector

from config import Config


def main():
    with open("schema.sql", encoding="utf-8") as f:
        sql = f.read()

    if Config.DB_NAME != "expense_tracker":
        sql = re.sub(r"\bexpense_tracker\b", Config.DB_NAME, sql)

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
    for statement in sql.split(";"):
        if statement.strip():
            cur.execute(statement)
    conn.commit()
    conn.close()
    print(f"Database '{Config.DB_NAME}' is ready.")


if __name__ == "__main__":
    main()
