"""Full integration test for Business Ledger app"""
from database import init_db, get_connection
from utils import today, format_currency, get_party_balance

def test_all():
    init_db()

    # Clean up
    conn = get_connection()
    conn.execute("DELETE FROM transaction_items")
    conn.execute("DELETE FROM payments")
    conn.execute("DELETE FROM transactions")
    conn.execute("DELETE FROM parties")
    conn.commit()
    conn.close()
    print("1. Cleaned existing data")

    # === ADD PARTIES ===
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("INSERT INTO parties (name, type, phone, address, opening_balance) VALUES (?, ?, ?, ?, ?)",
                   ("Rahul Trading Co.", "customer", "9876543210", "Mumbai", 5000.00))
    rahul_id = cursor.lastrowid

    cursor.execute("INSERT INTO parties (name, type, phone, address, opening_balance) VALUES (?, ?, ?, ?, ?)",
                   ("Priya Enterprises", "customer", "9876543211", "Delhi", 0.00))
    priya_id = cursor.lastrowid

    cursor.execute("INSERT INTO parties (name, type, phone, address, opening_balance) VALUES (?, ?, ?, ?, ?)",
                   ("Shyam Suppliers", "supplier", "9876543212", "Pune", -3000.00))
    shyam_id = cursor.lastrowid

    cursor.execute("INSERT INTO parties (name, type, phone, address, opening_balance) VALUES (?, ?, ?, ?, ?)",
                   ("Global Traders", "both", "9876543213", "Bangalore", 2000.00))
    global_id = cursor.lastrowid

    cursor.execute("INSERT INTO parties (name, type, phone, address, opening_balance) VALUES (?, ?, ?, ?, ?)",
                   ("Kiran Industries", "supplier", "9876543214", "Chennai", 0.00))
    kiran_id = cursor.lastrowid

    conn.commit()
    print("\n2. Parties added:")
    print("   Rahul ID=%d | Priya ID=%d | Shyam ID=%d | Global ID=%d | Kiran ID=%d" % (rahul_id, priya_id, shyam_id, global_id, kiran_id))
    conn.close()

    # === CREATE SALES ===
    conn = get_connection()
    cursor = conn.cursor()

    # Sale 1: Rahul Trading - 3 items, total 15000
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'sale', ?, ?, ?)",
                   (rahul_id, today(), 15000.00, "Office supplies"))
    tx1 = cursor.lastrowid
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx1, "Paper A4", 10, 200.00, 2000.00))
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx1, "Printer Ink", 5, 1500.00, 7500.00))
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx1, "Pens Box", 10, 550.00, 5500.00))

    # Sale 2: Priya Enterprises - 2 items, total 8500
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'sale', ?, ?, ?)",
                   (priya_id, today(), 8500.00, "Electronics order"))
    tx2 = cursor.lastrowid
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx2, "USB Cable", 20, 150.00, 3000.00))
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx2, "Mouse", 5, 1100.00, 5500.00))

    # Sale 3: Global Traders - 1 item, total 3200
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'sale', ?, ?, ?)",
                   (global_id, today(), 3200.00, "Bulk order"))
    tx3 = cursor.lastrowid
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx3, "Widget Pack", 4, 800.00, 3200.00))

    conn.commit()
    sales = conn.execute("SELECT id, party_id, total, notes FROM transactions WHERE type='sale'").fetchall()
    print("\n3. Sales created:")
    for s in sales:
        print("   TX#%d | Party ID=%d | Total: %s | %s" % (s["id"], s["party_id"], s["total"], s["notes"]))
    conn.close()

    # === CREATE PURCHASES ===
    conn = get_connection()
    cursor = conn.cursor()

    # Purchase 1: Shyam Suppliers - 2 items, total 12000
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'purchase', ?, ?, ?)",
                   (shyam_id, today(), 12000.00, "Raw materials"))
    tx4 = cursor.lastrowid
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx4, "Steel Sheet", 20, 400.00, 8000.00))
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx4, "Bolts Pack", 10, 400.00, 4000.00))

    # Purchase 2: Kiran Industries - 2 items, total 6500
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'purchase', ?, ?, ?)",
                   (kiran_id, today(), 6500.00, "Packaging material"))
    tx5 = cursor.lastrowid
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx5, "Cardboard Box", 50, 80.00, 4000.00))
    cursor.execute("INSERT INTO transaction_items (transaction_id, item_name, quantity, rate, amount) VALUES (?, ?, ?, ?, ?)",
                   (tx5, "Tape Roll", 25, 100.00, 2500.00))

    conn.commit()
    purchases = conn.execute("SELECT id, party_id, total, notes FROM transactions WHERE type='purchase'").fetchall()
    print("\n4. Purchases created:")
    for p in purchases:
        print("   TX#%d | Party ID=%d | Total: %s | %s" % (p["id"], p["party_id"], p["total"], p["notes"]))
    conn.close()

    # === RECORD PAYMENTS ===
    conn = get_connection()
    cursor = conn.cursor()

    # Payment 1: Rahul pays us 10000 cash
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'payment_received', ?, ?, ?)",
                   (rahul_id, today(), 10000.00, "Cash payment"))
    tx6 = cursor.lastrowid
    cursor.execute("INSERT INTO payments (transaction_id, party_id, amount, date, mode, reference) VALUES (?, ?, ?, ?, ?, ?)",
                   (tx6, rahul_id, 10000.00, today(), "Cash", ""))

    # Payment 2: We pay Shyam 5000 via bank
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'payment_made', ?, ?, ?)",
                   (shyam_id, today(), 5000.00, "Bank transfer"))
    tx7 = cursor.lastrowid
    cursor.execute("INSERT INTO payments (transaction_id, party_id, amount, date, mode, reference) VALUES (?, ?, ?, ?, ?, ?)",
                   (tx7, shyam_id, 5000.00, today(), "Bank", "NEFT-12345"))

    # Payment 3: Priya pays us 5000 via UPI
    cursor.execute("INSERT INTO transactions (party_id, type, date, total, notes) VALUES (?, 'payment_received', ?, ?, ?)",
                   (priya_id, today(), 5000.00, "UPI payment"))
    tx8 = cursor.lastrowid
    cursor.execute("INSERT INTO payments (transaction_id, party_id, amount, date, mode, reference) VALUES (?, ?, ?, ?, ?, ?)",
                   (tx8, priya_id, 5000.00, today(), "UPI", "UPI-98765"))

    conn.commit()
    payments = conn.execute("SELECT id, party_id, amount, mode, reference FROM payments").fetchall()
    print("\n5. Payments recorded:")
    for p in payments:
        print("   ID=%d | Party ID=%d | Amount: %s | Mode: %s | Ref: %s" % (p["id"], p["party_id"], p["amount"], p["mode"], p["reference"]))
    conn.close()

    # === VERIFY BALANCES ===
    print("\n6. Party Balances:")
    # Balance = opening + sales - purchases - payments_received + payments_made
    expected = {
        rahul_id: 5000 + 15000 - 0 - 10000 + 0,     # 10000
        priya_id: 0 + 8500 - 0 - 5000 + 0,            # 3500
        shyam_id: -3000 + 0 - 12000 - 0 + 5000,       # -10000 (we owe them)
        global_id: 2000 + 3200 - 0 - 0 + 0,           # 5200
        kiran_id: 0 + 0 - 6500 - 0 + 0,               # -6500 (we owe them)
    }
    conn = get_connection()
    parties = conn.execute("SELECT id, name FROM parties ORDER BY id").fetchall()
    all_ok = True
    for p in parties:
        balance = get_party_balance(p["id"])
        exp = expected[p["id"]]
        status = "OK" if balance == exp else "FAIL"
        if status == "FAIL":
            all_ok = False
        print("   %s: %.2f (expected: %.2f) [%s]" % (p["name"], balance, exp, status))
    conn.close()

    # === VERIFY DASHBOARD DATA ===
    conn = get_connection()
    today_sales = conn.execute("SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='sale' AND date=?", (today(),)).fetchone()[0]
    today_purchases = conn.execute("SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='purchase' AND date=?", (today(),)).fetchone()[0]
    today_received = conn.execute("SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='payment_received' AND date=?", (today(),)).fetchone()[0]
    today_made = conn.execute("SELECT COALESCE(SUM(total), 0) FROM transactions WHERE type='payment_made' AND date=?", (today(),)).fetchone()[0]
    conn.close()

    print("\n7. Dashboard Summary (today):")
    print("   Sales: %.2f" % today_sales)
    print("   Purchases: %.2f" % today_purchases)
    print("   Payments Received: %.2f" % today_received)
    print("   Payments Made: %.2f" % today_made)

    # Verify dashboard totals
    dash_ok = True
    if today_sales != 26700:
        print("   [FAIL] Expected sales 26700, got %s" % today_sales)
        dash_ok = False
    if today_purchases != 18500:
        print("   [FAIL] Expected purchases 18500, got %s" % today_purchases)
        dash_ok = False
    if today_received != 15000:
        print("   [FAIL] Expected received 15000, got %s" % today_received)
        dash_ok = False
    if today_made != 5000:
        print("   [FAIL] Expected made 5000, got %s" % today_made)
        dash_ok = False
    if dash_ok:
        print("   [OK] All dashboard totals correct")

    # === VERIFY RECORDS COUNT ===
    conn = get_connection()
    tx_count = conn.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
    items_count = conn.execute("SELECT COUNT(*) FROM transaction_items").fetchone()[0]
    payments_count = conn.execute("SELECT COUNT(*) FROM payments").fetchone()[0]
    parties_count = conn.execute("SELECT COUNT(*) FROM parties").fetchone()[0]
    conn.close()

    print("\n8. Record counts:")
    print("   Parties: %d" % parties_count)
    print("   Transactions: %d (expected 8: 3 sales + 2 purchases + 3 payments)" % tx_count)
    print("   Transaction Items: %d (expected 10: 3+2+1 sale items + 2+2 purchase items)" % items_count)
    print("   Payments: %d (expected 3)" % payments_count)

    count_ok = (parties_count == 5 and tx_count == 8 and items_count == 10 and payments_count == 3)
    if count_ok:
        print("   [OK] All counts correct")

    # === SUMMARY ===
    print("\n" + "=" * 50)
    if all_ok and dash_ok and count_ok:
        print("ALL TESTS PASSED")
    else:
        print("SOME TESTS FAILED")
    print("=" * 50)

if __name__ == "__main__":
    test_all()
