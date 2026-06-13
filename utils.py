from datetime import date, datetime

def today():
    return date.today().isoformat()

def format_currency(amount):
    return f"₹{amount:,.2f}"

def get_party_balance(party_id):
    from database import get_connection
    conn = get_connection()

    # Sales increase what party owes you
    sales = conn.execute(
        "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE party_id=? AND type='sale'", (party_id,)
    ).fetchone()[0]

    # Purchases decrease what party owes you (or increase what you owe them)
    purchases = conn.execute(
        "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE party_id=? AND type='purchase'", (party_id,)
    ).fetchone()[0]

    # Payments received from customer decrease what they owe
    payments_received = conn.execute(
        "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE party_id=? AND type='payment_received'", (party_id,)
    ).fetchone()[0]

    # Payments made to supplier decrease what you owe them
    payments_made = conn.execute(
        "SELECT COALESCE(SUM(total), 0) FROM transactions WHERE party_id=? AND type='payment_made'", (party_id,)
    ).fetchone()[0]

    opening = conn.execute(
        "SELECT opening_balance FROM parties WHERE id=?", (party_id,)
    ).fetchone()[0]

    conn.close()
    return opening + sales - purchases - payments_received + payments_made
