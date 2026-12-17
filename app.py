from flask import Flask, render_template, request, redirect, url_for, flash
from mysql.connector import Error as DBError

from config import Config
import database as db

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY


# DATA STRUCTURES
# MySQL is the permanent store. The list, stack and queue below are
# loaded from it on startup and kept in sync on every change.

class Stack:
    """LIFO - used to undo the most recently added expense."""

    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        return self.items.pop()

    def remove(self, item):
        self.items.remove(item)

    def is_empty(self):
        return len(self.items) == 0


class Queue:
    """FIFO - used to remove the oldest expense."""

    def __init__(self):
        self.items = []

    def enqueue(self, item):
        self.items.append(item)

    def dequeue(self):
        return self.items.pop(0)

    def remove(self, item):
        self.items.remove(item)

    def is_empty(self):
        return len(self.items) == 0


expenses = []            # List
expense_stack = Stack()  # Stack
expense_queue = Queue()  # Queue
loaded = False


def load_from_database():
    global loaded
    expenses.clear()
    expense_stack.items.clear()
    expense_queue.items.clear()

    for expense in db.fetch_all_expenses():  # ordered oldest -> newest
        expenses.append(expense)
        expense_stack.push(expense)
        expense_queue.enqueue(expense)
    loaded = True


@app.before_request
def ensure_loaded():
    if not loaded:
        try:
            load_from_database()
        except DBError as err:
            return render_template("db_error.html", error=err), 500


# HOME PAGE
@app.route("/")
def home():
    total = sum(item["amount"] for item in expenses)

    return render_template(
        "index.html",
        expenses=expenses,
        total=total
    )


# ADD EXPENSE
@app.route("/add", methods=["POST"])
def add_expense():
    name = request.form.get("name", "").strip()

    try:
        amount = round(float(request.form.get("amount", "")), 2)
    except ValueError:
        flash("Please enter a valid amount.")
        return redirect(url_for("home"))

    if not name or amount <= 0:
        flash("Enter a valid expense name and amount.")
        return redirect(url_for("home"))

    if len(name) > 100:
        flash("Expense name must be 100 characters or fewer.")
        return redirect(url_for("home"))

    # Dictionary (saved to MySQL, returned with its id)
    expense = db.insert_expense(name, amount)

    expenses.append(expense)        # List
    expense_stack.push(expense)     # Stack
    expense_queue.enqueue(expense)  # Queue

    flash("Expense added successfully!")
    return redirect(url_for("home"))


# UNDO LAST EXPENSE - STACK (LIFO)
@app.route("/undo")
def undo_expense():
    if not expense_stack.is_empty():
        last = expense_stack.pop()
        db.delete_expense(last["id"])
        expenses.remove(last)
        expense_queue.remove(last)
        flash(f"Last added expense '{last['name']}' was removed.")
    else:
        flash("No expense available to undo.")

    return redirect(url_for("home"))


# REMOVE OLDEST EXPENSE - QUEUE (FIFO)
@app.route("/remove-oldest")
def remove_oldest():
    if not expense_queue.is_empty():
        oldest = expense_queue.dequeue()
        db.delete_expense(oldest["id"])
        expenses.remove(oldest)
        expense_stack.remove(oldest)
        flash(f"Oldest expense '{oldest['name']}' was removed.")
    else:
        flash("No expense available in the queue.")

    return redirect(url_for("home"))


# RUN WEBSITE
if __name__ == "__main__":
    app.run(debug=True)
