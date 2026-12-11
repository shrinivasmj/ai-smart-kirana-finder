import os
import sqlite3

from werkzeug.security import check_password_hash, generate_password_hash


def get_auth_database_path(app_or_database_path):
    if isinstance(app_or_database_path, (str, os.PathLike)):
        return os.fspath(app_or_database_path)
    return app_or_database_path.config.get(
        "AUTH_DATABASE",
        os.path.join(app_or_database_path.instance_path, "users.sqlite3"),
    )


def get_connection(app_or_database_path):
    database_path = get_auth_database_path(app_or_database_path)
    os.makedirs(os.path.dirname(os.path.abspath(database_path)), exist_ok=True)
    connection = sqlite3.connect(database_path)
    connection.row_factory = sqlite3.Row
    return connection


def init_auth_database(app_or_database_path):
    with get_connection(app_or_database_path) as connection:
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


def create_user(app_or_database_path, name, email, password):
    normalized_email = normalize_email(email)
    password_hash = generate_password_hash(password)
    with get_connection(app_or_database_path) as connection:
        try:
            cursor = connection.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name.strip(), normalized_email, password_hash),
            )
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None


def authenticate_user(app_or_database_path, email, password):
    with get_connection(app_or_database_path) as connection:
        user = connection.execute(
            "SELECT id, name, email, password_hash FROM users WHERE email = ?",
            (normalize_email(email),),
        ).fetchone()

    if user and check_password_hash(user["password_hash"], password):
        return dict(user)
    return None
