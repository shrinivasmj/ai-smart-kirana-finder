import hmac
import secrets

from flask import Blueprint, current_app, flash, redirect, render_template, request, session, url_for

from services.auth_service import authenticate_user, create_user


auth_bp = Blueprint("auth", __name__)


def get_csrf_token():
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf_token"] = token
    return token


def valid_csrf_token():
    submitted = request.form.get("csrf_token", "")
    stored = session.get("csrf_token", "")
    return bool(submitted and stored and hmac.compare_digest(submitted, stored))


@auth_bp.app_context_processor
def auth_template_context():
    return {"csrf_token": get_csrf_token()}


@auth_bp.get("/login")
def login():
    if session.get("user_id") or session.get("demo_mode"):
        return redirect(url_for("index"))
    get_csrf_token()
    return render_template("login.html", next=request.args.get("next", "/app"))


@auth_bp.post("/login")
def login_post():
    if not valid_csrf_token():
        flash("Your session expired. Please try again.", "error")
        return redirect(url_for("auth.login"))

    email = request.form.get("email", "")
    password = request.form.get("password", "")
    user = authenticate_user(current_app, email, password)
    if not user:
        flash("Incorrect email or password.", "error")
        return redirect(url_for("auth.login", next=request.form.get("next", "/app")))

    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    session["user_email"] = user["email"]
    next_url = request.form.get("next", "/app")
    return redirect(next_url if next_url.startswith("/app") else "/app")


@auth_bp.get("/signup")
def signup():
    if session.get("user_id") or session.get("demo_mode"):
        return redirect(url_for("index"))
    get_csrf_token()
    return render_template("signup.html")


@auth_bp.post("/signup")
def signup_post():
    if not valid_csrf_token():
        flash("Your session expired. Please try again.", "error")
        return redirect(url_for("auth.signup"))

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "")
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if len(name) < 2:
        flash("Please enter your full name.", "error")
        return redirect(url_for("auth.signup"))
    if "@" not in email or "." not in email:
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("auth.signup"))
    if len(password) < 8:
        flash("Password must be at least 8 characters.", "error")
        return redirect(url_for("auth.signup"))
    if password != confirm_password:
        flash("Passwords do not match.", "error")
        return redirect(url_for("auth.signup"))

    user_id = create_user(current_app, name, email, password)
    if user_id is None:
        flash("An account with this email already exists.", "error")
        return redirect(url_for("auth.signup"))

    session.clear()
    session["user_id"] = user_id
    session["user_name"] = name
    session["user_email"] = email.strip().lower()
    return redirect(url_for("index"))


@auth_bp.get("/demo")
def demo():
    session.clear()
    session["demo_mode"] = True
    session["user_name"] = "Demo Explorer"
    return redirect(url_for("index"))


@auth_bp.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))
