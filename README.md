# SpendWise: Personal Expense Tracker

A web app for tracking daily expenses, built with **Python, Flask and MySQL**.
It is a Python Data Structures project: every expense is held in a **List**,
a **Stack** and a **Queue**, and each record is a **Dictionary**. A dedicated
page shows these structures live as you use the app.

## Features

- **Dashboard**: total, this month, today and average spend, monthly budget
  with a progress bar, a 7-day spending chart, a category breakdown (donut
  chart) and recent transactions
- **Expenses**: add expenses with category, date and note; search, filter by
  category and sort by date or amount; delete any expense
- **Undo last expense** with a Stack (LIFO)
- **Remove oldest expense** with a Queue (FIFO)
- **Data Structures page**: live view of the stack (top), the queue
  (front/rear), the list, a sample dictionary, an operation log and a
  time-complexity table
- **Export to CSV**
- Monthly budget saved in the database
- Indian number formatting (₹1,23,456.00), confirmation dialogs, toast
  messages and a responsive layout for mobile

## Data structures used

| Structure | Where | Operations |
|---|---|---|
| List | All expenses in insertion order | `append`, search, filter, `sorted()` |
| Dictionary | Each expense record, category settings | key lookup `expense["amount"]` |
| Stack (LIFO) | Undo last expense | `push`, `pop`, `peek` |
| Queue (FIFO) | Remove oldest expense | `enqueue`, `dequeue`, `front`, `rear` |

MySQL is the permanent store. When the app starts, it loads every expense
from the `expenses` table, oldest first, into the list, stack and queue.
Every add or delete updates MySQL and all three structures together, so they
always match and the data survives a restart.

## Tech stack

- Python 3, Flask
- MySQL 8 (`mysql-connector-python`)
- HTML, CSS and a small amount of vanilla JavaScript (no frameworks)

## Project structure

```
app.py               Flask routes, dashboard calculations, validation
data_structures.py   Stack, Queue and ExpenseStore classes
database.py          MySQL queries
config.py            Settings read from .env
init_db.py           Creates the database and tables (with optional sample data)
schema.sql           Table definitions
sample_data.sql      Demo expenses
templates/           base, dashboard, expenses, data_structures, db_error
static/              style.css, app.js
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

3. Create the database and tables, with demo data:

   ```bash
   python init_db.py --sample
   ```

   Leave out `--sample` to start with an empty tracker.

4. Run the app:

   ```bash
   python app.py
   ```

   Open http://127.0.0.1:5000 in your browser.

## Database

```sql
CREATE TABLE expenses (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    name          VARCHAR(100)   NOT NULL,
    amount        DECIMAL(10, 2) NOT NULL,
    category      VARCHAR(30)    NOT NULL DEFAULT 'Other',
    expense_date  DATE           NOT NULL,
    note          VARCHAR(255)   NULL,
    created_at    TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE settings (
    setting_key    VARCHAR(50)  PRIMARY KEY,
    setting_value  VARCHAR(255) NOT NULL
);
```

## Routes

| Method | URL | Action |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/expenses` | Expense list with search, filter and sort |
| GET | `/data-structures` | Live data structure view |
| POST | `/add` | Add an expense (push + enqueue) |
| POST | `/undo` | Undo the last expense (stack pop) |
| POST | `/remove-oldest` | Remove the oldest expense (queue dequeue) |
| POST | `/delete/<id>` | Delete a specific expense |
| POST | `/budget` | Update the monthly budget |
| GET | `/export.csv` | Download all expenses as CSV |
