
import sqlite3

DB_NAME = "tejtu_chat.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_table():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL COLLATE NOCASE UNIQUE,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            agent TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    columns = [
        row["name"]
        for row in cursor.execute(
            "PRAGMA table_info(messages)"
        ).fetchall()
    ]

    if "user_id" not in columns:
        cursor.execute(
            "ALTER TABLE messages ADD COLUMN user_id INTEGER"
        )

    conn.commit()
    conn.close()


# CREATE USER
def create_user(username, salt, password_hash):
    conn = get_connection()

    conn.execute("""
        INSERT INTO users (username, salt, password_hash)
        VALUES (?, ?, ?)
    """, (username, salt, password_hash))

    conn.commit()
    conn.close()


# GET USER
def get_user_by_username(username):
    conn = get_connection()

    user = conn.execute("""
        SELECT id, username, salt, password_hash
        FROM users
        WHERE username = ?
    """, (username,)).fetchone()

    conn.close()

    return dict(user) if user else None


# SAVE MESSAGE
def save_message(user_id, role, content, agent="TEJTU AI"):
    conn = get_connection()

    conn.execute("""
        INSERT INTO messages (user_id, role, content, agent)
        VALUES (?, ?, ?, ?)
    """, (user_id, role, content, agent))

    conn.commit()
    conn.close()


# GET USER MESSAGES
def get_messages(user_id):
    conn = get_connection()

    rows = conn.execute("""
        SELECT role, content, agent
        FROM messages
        WHERE user_id = ?
        ORDER BY id ASC
    """, (user_id,)).fetchall()

    conn.close()

    return [dict(row) for row in rows]


# CLEAR USER MESSAGES
def clear_messages(user_id):
    conn = get_connection()

    conn.execute("""
        DELETE FROM messages
        WHERE user_id = ?
    """, (user_id,))

    conn.commit()
    conn.close()
