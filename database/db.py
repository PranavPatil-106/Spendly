import sqlite3
from werkzeug.security import generate_password_hash

DATABASE_PATH = 'spendly.db'

def get_db():
    """
    Returns a connection to the SQLite database with dictionary-like
    row access and foreign key constraints enabled.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    """
    Creates the database schema if it doesn't already exist.
    """
    with get_db() as conn:
        # Create users table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Create expenses table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                category TEXT NOT NULL,
                date TEXT NOT NULL,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        conn.commit()

def seed_db():
    """
    Seeds the database with a demo user and sample expenses if it's empty.
    """
    with get_db() as conn:
        # Idempotency check: only seed if no users exist
        user = conn.execute("SELECT 1 FROM users LIMIT 1").fetchone()
        if user:
            return

        # Seed Demo User
        demo_user_password = generate_password_hash("demo123")
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            ("Demo User", "demo@spendly.com", demo_user_password)
        )
        user_id = cursor.lastrowid

        # Seed Sample Expenses
        # Categories: Food, Transport, Bills, Health, Entertainment, Shopping, Other
        sample_expenses = [
            (user_id, 15.50, "Food", "2026-07-01", "Lunch at Cafe"),
            (user_id, 45.00, "Transport", "2026-07-03", "Weekly fuel"),
            (user_id, 120.00, "Bills", "2026-07-05", "Electricity bill"),
            (user_id, 30.00, "Health", "2026-07-08", "Pharmacy"),
            (user_id, 25.00, "Entertainment", "2026-07-12", "Movie ticket"),
            (user_id, 60.00, "Shopping", "2026-07-15", "Groceries"),
            (user_id, 10.00, "Other", "2026-07-20", "Parking"),
            (user_id, 20.00, "Food", "2026-07-22", "Dinner"),
        ]

        conn.executemany(
            "INSERT INTO expenses (user_id, amount, category, date, description) VALUES (?, ?, ?, ?, ?)",
            sample_expenses
        )

        conn.commit()

def create_user(name, email, password):
    """
    Hashes the password and creates a new user in the database.
    Returns the new user's ID.
    Raises sqlite3.IntegrityError if the email is already taken.
    """
    password_hash = generate_password_hash(password)
    with get_db() as conn:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, password_hash)
        )
        conn.commit()
        return cursor.lastrowid

def get_user_by_email(email):
    """
    Retrieves a user by their email address.
    """
    with get_db() as conn:
        return conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
