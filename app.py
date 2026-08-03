from flask import Flask, render_template, request, redirect, url_for, flash, abort, session
from database.db import init_db, seed_db, create_user, get_user_by_email
from database.queries import get_user_by_id, get_summary_stats, get_recent_transactions, get_category_breakdown
from werkzeug.security import check_password_hash
from functools import wraps
import sqlite3
from datetime import datetime, timedelta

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
    user_id = session.get("user_id")
    user_info = get_user_by_id(user_id)

    # --- Date Filter Logic ---
    date_from = request.args.get("date_from")
    date_to = request.args.get("date_to")

    # Validate dates
    valid_from = None
    valid_to = None

    if date_from:
        try:
            datetime.strptime(date_from, "%Y-%m-%d")
            valid_from = date_from
        except ValueError:
            valid_from = None

    if date_to:
        try:
            datetime.strptime(date_to, "%Y-%m-%d")
            valid_to = date_to
        except ValueError:
            valid_to = None

    # Handle range error
    if valid_from and valid_to and valid_from > valid_to:
        flash("Start date must be before end date.")
        valid_from = None
        valid_to = None

    # Calculate Preset Ranges
    today = datetime.now()

    # This Month: 1st of current month to today
    this_month_from = today.replace(day=1).strftime("%Y-%m-%d")
    this_month_to = today.strftime("%Y-%m-%d")

    # Last 3 Months: 90 days ago to today
    three_months_from = (today - timedelta(days=90)).strftime("%Y-%m-%d")
    three_months_to = today.strftime("%Y-%m-%d")

    # Last 6 Months: 180 days ago to today
    six_months_from = (today - timedelta(days=180)).strftime("%Y-%m-%d")
    six_months_to = today.strftime("%Y-%m-%d")

    # Fetch data with valid filters
    summary_stats = get_summary_stats(user_id, valid_from, valid_to)
    transactions = get_recent_transactions(user_id, date_from=valid_from, date_to=valid_to)
    category_breakdown = get_category_breakdown(user_id, valid_from, valid_to)

    return render_template(
        "profile.html",
        user=user_info,
        stats=summary_stats,
        transactions=transactions,
        categories=category_breakdown,
        date_from=valid_from,
        date_to=valid_to,
        presets={
            "this_month": (this_month_from, this_month_to),
            "three_months": (three_months_from, three_months_to),
            "six_months": (six_months_from, six_months_to),
        }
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
