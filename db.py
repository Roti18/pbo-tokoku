import sqlite3
from pathlib import Path


def connect(path):
    """Buka koneksi; jalankan schema.sql jika tabel belum ada."""
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    if not conn.execute(
        "SELECT 1 FROM sqlite_master WHERE name = 'products'"
    ).fetchone():
        conn.executescript(
            Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        )
    return conn


def log_notification(db, order_code, channel, message):
    db.execute(
        "INSERT INTO notification_logs (order_code, channel, message) VALUES (?, ?, ?)",
        (order_code, channel, message),
    )
