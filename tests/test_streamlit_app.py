import pytest

from services.auth_service import (
    authenticate_user,
    create_user,
    init_auth_database,
)
from streamlit_app import normalize_browser_location, validate_search_radius


def test_auth_service_accepts_database_path(tmp_path):
    database_path = tmp_path / "instance" / "users.sqlite3"
    init_auth_database(database_path)

    user_id = create_user(
        database_path, "Test User", "test@example.com", "StrongPass123"
    )
    user = authenticate_user(database_path, "TEST@example.com", "StrongPass123")

    assert user_id is not None
    assert user["id"] == user_id


def test_normalize_browser_location_supports_geolocation_component_output():
    location = normalize_browser_location(
        {"latitude": "12.9716", "longitude": "77.5946", "accuracy": 10}
    )

    assert location == {"latitude": 12.9716, "longitude": 77.5946}


def test_normalize_browser_location_rejects_invalid_coordinates():
    assert normalize_browser_location(
        {"latitude": 91, "longitude": 77}
    ) is None


def test_validate_search_radius_enforces_configured_range():
    assert validate_search_radius("1500", 10000) == 1500

    with pytest.raises(ValueError, match="between 100 and 10000"):
        validate_search_radius(10001, 10000)

    with pytest.raises(ValueError, match="whole number"):
        validate_search_radius(1500.5, 10000)
