from database.db import get_db
from datetime import datetime

def format_currency(amount):
    """Formats a number as Indian Rupee currency string."""
    return f"₹{amount:,.2f}"

def get_user_by_id(user_id):
    """
    Retrieves user details by ID and formats the member_since date.
    """
    with get_db() as conn:
        user = conn.execute(
            "SELECT name, email, created_at FROM users WHERE id = ?",
            (user_id,)
        ).fetchone()

        if not user:
            return None

        # Format created_at (ISO string) to "Month YYYY"
        date_obj = datetime.strptime(user['created_at'], '%Y-%m-%d %H:%M:%S')
        member_since = date_obj.strftime('%B %Y')

        # Calculate initials
        name_parts = user['name'].split()
        initials = "".join([p[0].upper() for p in name_parts if p])[:2]

        return {
            "name": user['name'],
            "email": user['email'],
            "member_since": member_since,
            "initials": initials
        }

def get_summary_stats(user_id):
    """
    Calculates total spending, transaction count, and identifies the top category.
    """
    with get_db() as conn:
        # Total spend and count
        stats = conn.execute(
            "SELECT SUM(amount) as total, COUNT(*) as count FROM expenses WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        total = stats['total'] if stats['total'] else 0.0
        count = stats['count'] if stats['count'] else 0

        # Top category
        top_cat = conn.execute(
            "SELECT category FROM expenses WHERE user_id = ? GROUP BY category ORDER BY SUM(amount) DESC LIMIT 1",
            (user_id,)
        ).fetchone()

        top_category = top_cat['category'] if top_cat else "—"

        return {
            "total_spent": format_currency(total),
            "transaction_count": count,
            "top_category": top_category
        }

def get_recent_transactions(user_id, limit=10):
    """
    Retrieves the most recent transactions for a user.
    """
    with get_db() as conn:
        rows = conn.execute(
            "SELECT date, description, category, amount FROM expenses WHERE user_id = ? ORDER BY date DESC LIMIT ?",
            (user_id, limit)
        ).fetchall()

        return [
            {
                "date": row['date'],
                "description": row['description'],
                "category": row['category'],
                "amount": format_currency(row['amount'])
            }
            for row in rows
        ]

def get_category_breakdown(user_id):
    """
    Calculates spend per category and percentage of total.
    """
    with get_db() as conn:
        # Get all categories and their totals
        rows = conn.execute(
            "SELECT category, SUM(amount) as total FROM expenses WHERE user_id = ? GROUP BY category ORDER BY total DESC",
            (user_id,)
        ).fetchall()

        if not rows:
            return []

        overall_total = sum(row['total'] for row in rows)
        if overall_total == 0:
            return [{"category": row['category'], "amount": format_currency(0), "percentage": 0} for row in rows]

        # Calculate and round percentages
        results = []
        rounded_pcts = []

        for row in rows:
            pct = round((row['total'] / overall_total) * 100)
            rounded_pcts.append(pct)
            results.append({
                "category": row['category'],
                "amount": format_currency(row['total']),
                "percentage": pct
            })

        # Adjust the largest category to ensure sum is 100%
        diff = 100 - sum(rounded_pcts)
        if diff != 0:
            results[0]['percentage'] += diff

        return results
