
import sqlite3
from datetime import date, datetime

conn = sqlite3.connect("expenses.db")
cursor = conn.cursor()

# Create table if it does not exist
cursor.execute("""
CREATE TABLE IF NOT EXISTS expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    amount REAL NOT NULL,
    category TEXT,
    expense_date TEXT
)
""")
conn.commit()

# Add date column to the existing database if needed
cursor.execute("PRAGMA table_info(expenses)")
columns = [row[1] for row in cursor.fetchall()]

if "expense_date" not in columns:
    cursor.execute("ALTER TABLE expenses ADD COLUMN expense_date TEXT")
    conn.commit()


def add_expense():
    title = input("Enter expense name: ").strip()

    try:
        amount = float(input("Enter amount: "))
        if amount < 0:
            print("Amount cannot be negative!")
            return
    except ValueError:
        print("Invalid amount!")
        return

    category = input("Enter category: ").strip()
    expense_date = input(
        "Enter date (YYYY-MM-DD) or press Enter for today: "
    ).strip()

    if expense_date == "":
        expense_date = date.today().isoformat()
    else:
        try:
            datetime.strptime(expense_date, "%Y-%m-%d")
        except ValueError:
            print("Invalid date! Use YYYY-MM-DD.")
            return

    cursor.execute("""
        INSERT INTO expenses (title, amount, category, expense_date)
        VALUES (?, ?, ?, ?)
    """, (title, amount, category, expense_date))

    conn.commit()
    print("Expense added successfully!")


def view_expenses():
    cursor.execute("""
        SELECT id, title, amount, category, expense_date
        FROM expenses
    """)
    rows = cursor.fetchall()

    if not rows:
        print("No expenses found!")
        return

    print("\nID | Name | Amount | Category | Date")
    for row in rows:
        print(row)


def total_expenses():
    cursor.execute("SELECT SUM(amount) FROM expenses")
    total = cursor.fetchone()[0]
    print("Total expenses: ₹", total if total is not None else 0)


def category_totals():
    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
    """)
    rows = cursor.fetchall()

    if rows:
        for category, total in rows:
            print(category, ": ₹", total)
    else:
        print("No expenses found!")


def delete_expense():
    view_expenses()

    try:
        expense_id = int(input("Enter expense ID to delete: "))
        cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        conn.commit()

        if cursor.rowcount > 0:
            print("Expense deleted successfully!")
        else:
            print("Expense ID not found!")
    except ValueError:
        print("Invalid ID!")


def search_expense():
    title = input("Enter expense name to search: ").strip()

    cursor.execute("""
        SELECT id, title, amount, category, expense_date
        FROM expenses
        WHERE title LIKE ?
    """, ("%" + title + "%",))
    rows = cursor.fetchall()

    if rows:
        for row in rows:
            print(row)
    else:
        print("No expense found!")


def search_category():
    category = input("Enter category to search: ").strip()

    cursor.execute("""
        SELECT id, title, amount, category, expense_date
        FROM expenses
        WHERE category LIKE ?
    """, ("%" + category + "%",))
    rows = cursor.fetchall()

    if rows:
        for row in rows:
            print(row)
    else:
        print("No expenses found in this category!")


def update_expense():
    view_expenses()

    try:
        expense_id = int(input("Enter expense ID to update: "))
        amount = float(input("Enter new amount: "))

        if amount < 0:
            print("Amount cannot be negative!")
            return

        cursor.execute("""
            UPDATE expenses SET amount = ? WHERE id = ?
        """, (amount, expense_id))
        conn.commit()

        if cursor.rowcount > 0:
            print("Expense updated successfully!")
        else:
            print("Expense ID not found!")
    except ValueError:
        print("Invalid input!")


while True:
    print("\n===== EXPENSE TRACKER =====")
    print("1. Add Expense")
    print("2. View Expenses")
    print("3. Total Expenses")
    print("4. Category-wise Total")
    print("5. Delete Expense")
    print("6. Search Expense")
    print("7. Update Expense")
    print("8. Exit")
    print("9. Search by Category")

    choice = input("Enter your choice: ").strip()

    if choice == "1":
        add_expense()
    elif choice == "2":
        view_expenses()
    elif choice == "3":
        total_expenses()
    elif choice == "4":
        category_totals()
    elif choice == "5":
        delete_expense()
    elif choice == "6":
        search_expense()
    elif choice == "7":
        update_expense()
    elif choice == "8":
        print("Thank you for using Expense Tracker!")
        break
    elif choice == "9":
        search_category()
    else:
        print("Invalid choice! Please enter 1 to 9.")

conn.close()
