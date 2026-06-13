import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "ledger.db")

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS parties (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT DEFAULT 'customer',
        phone TEXT DEFAULT '',
        address TEXT DEFAULT '',
        opening_balance REAL DEFAULT 0.0
    );

    CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        party_id INTEGER NOT NULL,
        type TEXT NOT NULL,
        date TEXT NOT NULL,
        total REAL DEFAULT 0.0,
        notes TEXT DEFAULT '',
        created_at TEXT DEFAULT (datetime('now')),
        FOREIGN KEY (party_id) REFERENCES parties(id)
    );

    CREATE TABLE IF NOT EXISTS transaction_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        transaction_id INTEGER NOT NULL,
        item_name TEXT NOT NULL,
        quantity REAL DEFAULT 0.0,
        rate REAL DEFAULT 0.0,
        amount REAL DEFAULT 0.0,
        FOREIGN KEY (transaction_id) REFERENCES transactions(id)
    );

    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        transaction_id INTEGER,
        party_id INTEGER NOT NULL,
        amount REAL DEFAULT 0.0,
        date TEXT NOT NULL,
        mode TEXT DEFAULT 'cash',
        reference TEXT DEFAULT '',
        FOREIGN KEY (transaction_id) REFERENCES transactions(id),
        FOREIGN KEY (party_id) REFERENCES parties(id)
    );

    CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY CHECK (id = 1),
        business_name TEXT DEFAULT 'My Business',
        address TEXT DEFAULT '',
        phone TEXT DEFAULT '',
        gst_number TEXT DEFAULT ''
    );

    INSERT OR IGNORE INTO settings (id) VALUES (1);
    """)

    conn.commit()
    conn.close()
