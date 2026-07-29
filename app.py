from flask import Flask, render_template, request, redirect, url_for, flash, abort, session
from database.db import init_db, seed_db, create_user, get_user_by_email
from werkzeug.security import check_password_hash
from functools import wraps
import sqlite3

app = Flask(__name__)
app.secret_key = 'dev-secret-key-for-spendly'


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            flash("Please log in to access this page.")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def guest_only(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is not None:
            flash("You are already logged in.")
            return redirect(url_for('profile'))
        return f(*args, **kwargs)
    return decorated_function


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
@guest_only
def register():
    if request.method == "GET":
        return render_template("register.html")

    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")
        confirm_password = request.form.get("confirm_password")

        if not all([name, email, password, confirm_password]):
            flash("All fields are required.")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.")
            return render_template("register.html")

        try:
            create_user(name, email, password)
        except sqlite3.IntegrityError:
            flash("Email already registered.")
            return render_template("register.html")

        flash("Account created successfully! Please sign in.")
        return redirect(url_for('login'))

    abort(405)


@app.route("/login", methods=["GET", "POST"])
@guest_only
def login():
    if request.method == "GET":
        return render_template("login.html")

    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if not email or not password:
            flash("Email and password are required.")
            return render_template("login.html")

        user = get_user_by_email(email)
        if user and check_password_hash(user['password_hash'], password):
            session["user_id"] = user['id']
            flash("Welcome back!")
            return redirect(url_for('profile'))
        else:
            flash("Invalid email or password.")
            return render_template("login.html")

    abort(405)


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for('login'))


@app.route("/profile")
@login_required
def profile():
    # Hardcoded user data
    user_info = {
        "name": "Alex Johnson",
        "email": "alex.j@example.com",
        "member_since": "January 2024",
        "initials": "AJ"
    }

    # Summary statistics
    summary_stats = {
        "total_spent": "₹45,200",
        "transaction_count": 128,
        "top_category": "Dining"
    }

    # Recent transaction history
    transactions = [
        {"date": "2024-07-28", "description": "Starbucks Coffee", "category": "Dining", "amount": "₹350"},
        {"date": "2024-07-27", "description": "Amazon AWS", "category": "Services", "amount": "₹1,200"},
        {"date": "2024-07-26", "description": "Uber Ride", "category": "Transport", "amount": "₹450"},
        {"date": "2024-07-25", "description": "Grocery Store", "category": "Groceries", "amount": "₹2,100"},
        {"date": "2024-07-24", "description": "Netflix Subscription", "category": "Entertainment", "amount": "₹499"},
    ]

    # Category breakdown for the progress bars
    category_breakdown = [
        {"category": "Dining", "amount": "₹12,000", "percentage": 26},
        {"category": "Services", "amount": "₹8,000", "percentage": 18},
        {"category": "Transport", "amount": "₹5,000", "percentage": 11},
        {"category": "Groceries", "amount": "₹7,000", "percentage": 15},
        {"category": "Others", "amount": "₹13,200", "percentage": 30},
    ]

    return render_template(
        "profile.html",
        user=user_info,
        stats=summary_stats,
        transactions=transactions,
        categories=category_breakdown
    )



@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


with app.app_context():
    init_db()
    seed_db()


if __name__ == "__main__":
    app.run(debug=True, port=5001)
