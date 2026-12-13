from services.auth_service import (
    authenticate_user,
    create_user,
    init_auth_database,
)


def test_auth_service_accepts_database_path(tmp_path):
    database_path = tmp_path / "instance" / "users.sqlite3"
    init_auth_database(database_path)

    user_id = create_user(
        database_path, "Test User", "test@example.com", "StrongPass123"
    )
    user = authenticate_user(database_path, "TEST@example.com", "StrongPass123")

    assert user_id is not None
    assert user["id"] == user_id
