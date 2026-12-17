import csv
import io
from datetime import date, timedelta

from flask import (Flask, Response, flash, redirect, render_template,
                   request, url_for)
from mysql.connector import Error as DBError

import database as db
from config import Config
from data_structures import ExpenseStore

app = Flask(__name__)
app.secret_key = Config.SECRET_KEY

store = ExpenseStore()

# Dictionary of categories: name -> icon and colour used in the UI
CATEGORIES = {
    "Food":          {"icon": "🍔", "color": "#f97316"},
    "Transport":     {"icon": "🚌", "color": "#0ea5e9"},
    "Shopping":      {"icon": "🛍️", "color": "#ec4899"},
    "Bills":         {"icon": "🧾", "color": "#8b5cf6"},
    "Health":        {"icon": "💊", "color": "#10b981"},
    "Education":     {"icon": "📚", "color": "#6366f1"},
    "Entertainment": {"icon": "🎬", "color": "#f59e0b"},
    "Other":         {"icon": "📦", "color": "#64748b"},
}

SORT_OPTIONS = {
    "newest": ("Newest first", lambda e: (e["expense_date"], e["id"]), True),
    "oldest": ("Oldest first", lambda e: (e["expense_date"], e["id"]), False),
    "high":   ("Amount: high to low", lambda e: e["amount"], True),
    "low":    ("Amount: low to high", lambda e: e["amount"], False),
}


# ---------- helpers ----------

@app.template_filter("inr")
def format_inr(value):
    """12345678.5 -> 1,23,45,678.50 (Indian digit grouping)."""
    value = float(value or 0)
    sign = "-" if value < 0 else ""
    whole, frac = f"{abs(value):.2f}".split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups) + "," + tail
    return f"{sign}{whole}.{frac}"


def back_to(default_endpoint):
    target = request.form.get("next", "")
    if target.startswith("/") and not target.startswith("//"):
        return redirect(target)
    return redirect(url_for(default_endpoint))


def monthly_budget():
    try:
        return float(db.get_setting("monthly_budget", "0"))
    except ValueError:
        return 0.0


@app.before_request
def ensure_loaded():
    if request.endpoint == "static" or store.loaded:
        return None
    try:
        store.load(db.fetch_all_expenses())
    except DBError as err:
        return render_template("db_error.html", error=err), 500
    return None


@app.errorhandler(DBError)
def database_error(err):
    return render_template("db_error.html", error=err), 500


@app.context_processor
def inject_globals():
    return {"categories": CATEGORIES, "today": date.today()}


# ---------- pages ----------

@app.route("/")
def dashboard():
    expenses = store.expenses
    today = date.today()
    month_start = today.replace(day=1)

    month_items = [e for e in expenses if e["expense_date"] >= month_start]
    month_total = sum(e["amount"] for e in month_items)
    today_total = sum(e["amount"] for e in expenses if e["expense_date"] == today)
    total = store.total()
    average = total / len(expenses) if expenses else 0
    highest = max(expenses, key=lambda e: e["amount"]) if expenses else None

    # category breakdown for this month (dictionary: category -> amount)
    by_category = {}
    for e in month_items:
        by_category[e["category"]] = by_category.get(e["category"], 0) + e["amount"]
    breakdown = []
    offset = 0
    for name, amount in sorted(by_category.items(), key=lambda kv: kv[1], reverse=True):
        share = amount / month_total * 100 if month_total else 0
        breakdown.append({
            "name": name, "amount": amount, "share": share, "offset": offset,
            **CATEGORIES.get(name, CATEGORIES["Other"]),
        })
        offset += share

    # last 7 days
    days = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        amount = sum(e["amount"] for e in expenses if e["expense_date"] == d)
        days.append({"label": d.strftime("%a"), "date": d, "amount": amount})
    peak = max((d["amount"] for d in days), default=0)
    for d in days:
        d["height"] = (d["amount"] / peak * 100) if peak else 0

    budget = monthly_budget()
    budget_used = (month_total / budget * 100) if budget else 0

    recent = sorted(expenses, key=lambda e: (e["expense_date"], e["id"]), reverse=True)[:6]

    return render_template(
        "dashboard.html",
        active="dashboard",
        total=total,
        count=len(expenses),
        month_total=month_total,
        month_count=len(month_items),
        today_total=today_total,
        average=average,
        highest=highest,
        breakdown=breakdown,
        days=days,
        week_total=sum(d["amount"] for d in days),
        budget=budget,
        budget_used=budget_used,
        budget_left=budget - month_total,
        recent=recent,
        month_name=today.strftime("%B %Y"),
    )


@app.route("/expenses")
def expenses_page():
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "")
    sort = request.args.get("sort", "newest")
    if sort not in SORT_OPTIONS:
        sort = "newest"

    items = store.expenses
    if query:
        q = query.lower()
        items = [e for e in items
                 if q in e["name"].lower() or q in (e["note"] or "").lower()]
    if category in CATEGORIES:
        items = [e for e in items if e["category"] == category]

    _, key, reverse = SORT_OPTIONS[sort]
    items = sorted(items, key=key, reverse=reverse)

    return render_template(
        "expenses.html",
        active="expenses",
        items=items,
        filtered_total=sum(e["amount"] for e in items),
        query=query,
        category=category,
        sort=sort,
        sort_options=SORT_OPTIONS,
        stack_top=store.stack.peek(),
        queue_front=store.queue.front(),
    )


@app.route("/data-structures")
def data_structures_page():
    return render_template(
        "data_structures.html",
        active="ds",
        stack_items=list(reversed(store.stack.items)),   # top first
        queue_items=store.queue.items,
        list_items=store.expenses,
        sample=store.stack.peek(),
        log=store.log,
    )


# ---------- actions ----------

@app.route("/add", methods=["POST"])
def add_expense():
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "Other")
    note = request.form.get("note", "").strip() or None

    try:
        amount = round(float(request.form.get("amount", "")), 2)
    except ValueError:
        flash("Please enter a valid amount.", "error")
        return back_to("expenses_page")

    try:
        expense_date = date.fromisoformat(request.form.get("expense_date", ""))
    except ValueError:
        expense_date = date.today()

    if not name or amount <= 0:
        flash("Enter an expense name and an amount greater than zero.", "error")
        return back_to("expenses_page")
    if len(name) > 100:
        flash("Expense name must be 100 characters or fewer.", "error")
        return back_to("expenses_page")
    if amount > 10_000_000:
        flash("That amount looks too large. Please check it.", "error")
        return back_to("expenses_page")
    if expense_date > date.today():
        flash("The expense date cannot be in the future.", "error")
        return back_to("expenses_page")
    if category not in CATEGORIES:
        category = "Other"
    if note and len(note) > 255:
        note = note[:255]

    expense = db.insert_expense(name, amount, category, expense_date, note)
    store.add(expense)

    flash(f"Added '{name}' for ₹{format_inr(amount)}.", "success")
    return back_to("expenses_page")


@app.route("/delete/<int:expense_id>", methods=["POST"])
def delete_expense(expense_id):
    expense = store.find(expense_id)
    if expense is None:
        flash("That expense no longer exists.", "error")
    else:
        db.delete_expense(expense_id)
        store.delete(expense_id)
        flash(f"Deleted '{expense['name']}'.", "success")
    return back_to("expenses_page")


@app.route("/undo", methods=["POST"])
def undo_expense():
    if store.stack.is_empty():
        flash("Nothing to undo. The stack is empty.", "info")
    else:
        db.delete_expense(store.stack.peek()["id"])
        last = store.undo_last()
        flash(f"Stack pop: removed the last added expense '{last['name']}'.", "success")
    return back_to("expenses_page")


@app.route("/remove-oldest", methods=["POST"])
def remove_oldest():
    if store.queue.is_empty():
        flash("Nothing to remove. The queue is empty.", "info")
    else:
        db.delete_expense(store.queue.front()["id"])
        oldest = store.remove_oldest()
        flash(f"Queue dequeue: removed the oldest expense '{oldest['name']}'.", "success")
    return back_to("expenses_page")


@app.route("/budget", methods=["POST"])
def update_budget():
    try:
        value = round(float(request.form.get("budget", "")), 2)
        if value <= 0:
            raise ValueError
    except ValueError:
        flash("Enter a budget greater than zero.", "error")
        return redirect(url_for("dashboard"))
    db.set_setting("monthly_budget", value)
    flash(f"Monthly budget set to ₹{format_inr(value)}.", "success")
    return redirect(url_for("dashboard"))


@app.route("/export.csv")
def export_csv():
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["ID", "Name", "Category", "Amount", "Date", "Note"])
    for e in sorted(store.expenses, key=lambda e: (e["expense_date"], e["id"])):
        writer.writerow([e["id"], e["name"], e["category"], f"{e['amount']:.2f}",
                         e["expense_date"].isoformat(), e["note"] or ""])
    return Response(
        "﻿" + buffer.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=expenses.csv"},
    )


if __name__ == "__main__":
    app.run(debug=True)
