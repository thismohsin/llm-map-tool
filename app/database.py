import sqlite3
from datetime import datetime, timedelta
import os

class Database:
    def __init__(self, db_path="data/expenses.db"):
        self.db_path = db_path
        # Ensure data directory exists
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Create tables and seed with sample data"""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Create expenses table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check if we need to seed data
        cursor.execute("SELECT COUNT(*) as count FROM expenses")
        count = cursor.fetchone()["count"]

        if count == 0:
            print("📊 Seeding sample expenses...")
            self._seed_data(cursor)

        conn.commit()
        conn.close()

    def _seed_data(self, cursor):
        """Add sample expenses for testing"""
        today = datetime.now()

        sample_expenses = [
            # This week
            (15.50, "Coffee and pastry", "food", (today - timedelta(days=1)).strftime("%Y-%m-%d")),
            (45.00, "Grocery shopping", "food", (today - timedelta(days=2)).strftime("%Y-%m-%d")),
            (12.00, "Uber ride", "transport", (today - timedelta(days=2)).strftime("%Y-%m-%d")),
            (25.00, "Movie tickets", "entertainment", (today - timedelta(days=3)).strftime("%Y-%m-%d")),
            (8.50, "Lunch", "food", (today - timedelta(days=4)).strftime("%Y-%m-%d")),

            # Last week
            (67.00, "Gas station", "transport", (today - timedelta(days=7)).strftime("%Y-%m-%d")),
            (120.00, "Restaurant dinner", "food", (today - timedelta(days=8)).strftime("%Y-%m-%d")),
            (35.00, "Book purchase", "entertainment", (today - timedelta(days=9)).strftime("%Y-%m-%d")),
            (89.00, "Grocery shopping", "food", (today - timedelta(days=10)).strftime("%Y-%m-%d")),

            # Last month
            (200.00, "Electric bill", "utilities", (today - timedelta(days=20)).strftime("%Y-%m-%d")),
            (50.00, "Internet bill", "utilities", (today - timedelta(days=25)).strftime("%Y-%m-%d")),
        ]

        cursor.executemany(
            "INSERT INTO expenses (amount, description, category, date) VALUES (?, ?, ?, ?)",
            sample_expenses
        )

        print(f"✅ Added {len(sample_expenses)} sample expenses")

    def list_expenses(self, category=None, start_date=None, end_date=None, limit=100):
        """List expenses with optional filters"""
        conn = self.get_connection()
        cursor = conn.cursor()

        query = "SELECT * FROM expenses WHERE 1=1"
        params = []

        if category:
            query += " AND category = ?"
            params.append(category)

        if start_date:
            query += " AND date >= ?"
            params.append(start_date)

        if end_date:
            query += " AND date <= ?"
            params.append(end_date)

        query += " ORDER BY date DESC LIMIT ?"
        params.append(limit)

        cursor.execute(query, params)
        rows = cursor.fetchall()

        expenses = []
        for row in rows:
            expenses.append({
                "id": row["id"],
                "amount": row["amount"],
                "description": row["description"],
                "category": row["category"],
                "date": row["date"]
            })

        conn.close()
        return expenses