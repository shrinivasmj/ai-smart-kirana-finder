from app import create_app
from config import Config


def test_health_endpoint():
    app = create_app()
    client = app.test_client()

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.get_json()["success"] is True


def test_index_loads():
    app = create_app()
    response = app.test_client().get("/")

    assert response.status_code == 200
    assert b"AI Smart Kirana Finder" in response.data


def test_nearby_rejects_invalid_coordinates():
    app = create_app()
    response = app.test_client().post(
        "/api/shops/nearby",
        json={"latitude": 100, "longitude": 77, "radius": 1500},
    )

    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_app_requires_login_or_demo():
    app = create_app()
    response = app.test_client().get("/app")

    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_demo_opens_app_without_account():
    app = create_app()
    client = app.test_client()
    response = client.get("/demo", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/app")
    assert client.get("/app").status_code == 200


def test_signup_and_correct_login(tmp_path):
    class TestAuthConfig(Config):
        TESTING = True
        AUTH_DATABASE = str(tmp_path / "auth.sqlite3")
        SECRET_KEY = "test-secret"

    app = create_app(TestAuthConfig)
    client = app.test_client()

    signup_page = client.get("/signup")
    assert signup_page.status_code == 200
    with client.session_transaction() as browser_session:
        csrf_token = browser_session["csrf_token"]

    signup_response = client.post(
        "/signup",
        data={
            "csrf_token": csrf_token,
            "name": "Test User",
            "email": "test@example.com",
            "password": "StrongPass123",
            "confirm_password": "StrongPass123",
        },
        follow_redirects=False,
    )
    assert signup_response.status_code == 302
    assert signup_response.headers["Location"].endswith("/app")

    client.get("/logout")
    login_page = client.get("/login")
    assert login_page.status_code == 200
    with client.session_transaction() as browser_session:
        csrf_token = browser_session["csrf_token"]

    wrong_login = client.post(
        "/login",
        data={
            "csrf_token": csrf_token,
            "email": "test@example.com",
            "password": "WrongPassword",
            "next": "/app",
        },
        follow_redirects=False,
    )
    assert wrong_login.status_code == 302
    assert client.get("/app").status_code == 302

    login_page = client.get("/login")
    with client.session_transaction() as browser_session:
        csrf_token = browser_session["csrf_token"]
    correct_login = client.post(
        "/login",
        data={
            "csrf_token": csrf_token,
            "email": "test@example.com",
            "password": "StrongPass123",
            "next": "/app",
        },
        follow_redirects=False,
    )
    assert correct_login.status_code == 302
    assert correct_login.headers["Location"].endswith("/app")
    assert client.get("/app").status_code == 200
