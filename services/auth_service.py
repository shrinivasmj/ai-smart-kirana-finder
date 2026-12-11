import os
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash


def get_auth_database_path(app):
    return app.config.get("AUTH_DATABASE", os.path.join(app.instance_path, "users.sqlite3"))


def get_connection(app):
    database_path = get_auth_database_path(app)
    os.makedirs(os.path.dirname(database_path), exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_auth_database(app):
    with get_connection(app) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def normalize_email(email):
    return email.strip().lower()


def create_user(app, name, email, password):
    normalized_email = normalize_email(email)
    password_hash = generate_password_hash(password)
    with get_connection(app) as connection:
        try:
            cursor = connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name.strip(), normalized_email, password_hash),
            )
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None


def authenticate_user(app, email, password):
    with get_connection(app) as connection:
        user = connection.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (normalize_email(email),),
        ).fetchone()

    if user and check_password_hash(user["password_hash"], password):
        return dict(user)
    return None
