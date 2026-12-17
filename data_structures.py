"""Data structures used by the expense tracker.

    List        -> every expense, in the order it was added
    Dictionary  -> a single expense record  {id, name, amount, ...}
    Stack       -> LIFO, used to undo the most recently added expense
    Queue       -> FIFO, used to remove the oldest expense

MySQL keeps the data permanently. ExpenseStore loads the rows into these
structures on startup and keeps all of them in sync after every change.
"""
from datetime import datetime


class Stack:
    """Last In, First Out."""

    def __init__(self):
        self.items = []

    def push(self, item):          # O(1)
        self.items.append(item)

    def pop(self):                 # O(1)
        if self.is_empty():
            raise IndexError("pop from empty stack")
        return self.items.pop()

    def peek(self):                # O(1)
        return None if self.is_empty() else self.items[-1]

    def remove(self, item):        # O(n)
        self.items.remove(item)

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

    def clear(self):
        self.items.clear()


class Queue:
    """First In, First Out."""

    def __init__(self):
        self.items = []

    def enqueue(self, item):       # O(1)
        self.items.append(item)

    def dequeue(self):             # O(n) on a Python list
        if self.is_empty():
            raise IndexError("dequeue from empty queue")
        return self.items.pop(0)

    def front(self):               # O(1)
        return None if self.is_empty() else self.items[0]

    def rear(self):                # O(1)
        return None if self.is_empty() else self.items[-1]

    def remove(self, item):        # O(n)
        self.items.remove(item)

    def is_empty(self):
        return len(self.items) == 0

    def size(self):
        return len(self.items)

    def clear(self):
        self.items.clear()


class ExpenseStore:
    """Keeps the list, stack and queue in step with each other."""

    LOG_LIMIT = 12

    def __init__(self):
        self.expenses = []        # List
        self.stack = Stack()      # Stack
        self.queue = Queue()      # Queue
        self.log = []             # recent operations, newest first
        self.loaded = False

    def load(self, rows):
        self.expenses.clear()
        self.stack.clear()
        self.queue.clear()
        for expense in rows:      # rows arrive oldest first
            self.expenses.append(expense)
            self.stack.push(expense)
            self.queue.enqueue(expense)
        self.loaded = True
        self._record("LOAD", f"Loaded {len(rows)} expenses from MySQL")

    def add(self, expense):
        self.expenses.append(expense)
        self.stack.push(expense)
        self.queue.enqueue(expense)
        self._record("PUSH / ENQUEUE", f"Added '{expense['name']}'")

    def undo_last(self):
        expense = self.stack.pop()
        self.expenses.remove(expense)
        self.queue.remove(expense)
        self._record("POP", f"Undo removed '{expense['name']}' (stack top)")
        return expense

    def remove_oldest(self):
        expense = self.queue.dequeue()
        self.expenses.remove(expense)
        self.stack.remove(expense)
        self._record("DEQUEUE", f"Removed '{expense['name']}' (queue front)")
        return expense

    def delete(self, expense_id):
        expense = self.find(expense_id)
        if expense is None:
            return None
        self.expenses.remove(expense)
        self.stack.remove(expense)
        self.queue.remove(expense)
        self._record("DELETE", f"Deleted '{expense['name']}' from all structures")
        return expense

    def find(self, expense_id):   # linear search, O(n)
        for expense in self.expenses:
            if expense["id"] == expense_id:
                return expense
        return None

    def total(self):
        return sum(e["amount"] for e in self.expenses)

    def _record(self, operation, message):
        self.log.insert(0, {
            "operation": operation,
            "message": message,
            "time": datetime.now().strftime("%I:%M:%S %p"),
        })
        del self.log[self.LOG_LIMIT:]
