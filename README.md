# Personal Expense Tracker

A Flask web app for recording daily expenses, backed by a MySQL database.
Built as a Python Data Structures mini-project: every expense is kept in a
**List**, a **Stack** and a **Queue**, and stored as a **Dictionary**.

| Feature | Data structure | Behaviour |
|---|---|---|
| Expense history | List | All expenses in the order they were added |
| Each expense | Dictionary | `{"id", "name", "amount", "created_at"}` |
| Undo last expense | Stack (LIFO) | Removes the most recently added expense |
| Remove oldest expense | Queue (FIFO) | Removes the expense that was added first |

MySQL is the permanent store. When the app starts it loads every expense from
the `expenses` table into the list, stack and queue; adding or removing an
expense updates both the database and the three structures, so the data
survives a restart.

## Tech stack

- Python 3, Flask
- MySQL 8 (`mysql-connector-python`)
- HTML + CSS (Jinja templates)

## Project structure

```
app.py            Flask routes + Stack and Queue classes
database.py       MySQL queries (insert, fetch, delete)
config.py         Settings read from .env
init_db.py        Creates the database and table
schema.sql        Table definition
templates/        index.html, db_error.html
static/style.css  Styling
```

## Setup

1. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and set your MySQL password:

   ```bash
   cp .env.example .env
   ```

3. Create the database and table:

   ```bash
   python init_db.py
   ```

4. Run the app:

   ```bash
   python app.py
   ```

   Open http://127.0.0.1:5000 in your browser.

## Database table

```sql
CREATE TABLE expenses (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(100)   NOT NULL,
    amount      DECIMAL(10, 2) NOT NULL,
    created_at  TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

## Routes

| Method | URL | Action |
|---|---|---|
| GET | `/` | Show total and expense history |
| POST | `/add` | Add an expense |
| GET | `/undo` | Undo the last expense (stack pop) |
| GET | `/remove-oldest` | Remove the oldest expense (queue dequeue) |
