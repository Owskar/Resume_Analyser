import sqlite3
from config import Config
from contextlib import contextmanager


@contextmanager
def get_db():
    conn = sqlite3.connect(Config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        with open("data/schema.sql", "r") as f:
            conn.executescript(f.read())

        # Check if admin exists, if not create default admin
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE role = "admin" LIMIT 1')
        if not cursor.fetchone():
            from utils.auth import Auth

            Auth.register_user(
                username="admin",
                email="admin@example.com",
                password="admin123",
                role="admin",
            )
