import sqlite3
from datetime import datetime

DB_NAME = "orders.db"


def init_db():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            pubg_id TEXT,
            uc_amount INTEGER,
            price INTEGER,
            status TEXT DEFAULT 'pending',
            created_at TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def add_order(user_id, username, pubg_id, uc_amount, price):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO orders (user_id, username, pubg_id, uc_amount, price, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, username, pubg_id, uc_amount, price, datetime.now().strftime("%Y-%m-%d %H:%M")),
    )
    conn.commit()
    order_id = cur.lastrowid
    conn.close()
    return order_id


def update_status(order_id, status):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    conn.close()


def get_order(order_id):
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT * FROM orders WHERE id=?", (order_id,))
    row = cur.fetchone()
    conn.close()
    return row


def get_stats():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*), SUM(price) FROM orders WHERE status='confirmed'")
    row = cur.fetchone()
    conn.close()
    return row
