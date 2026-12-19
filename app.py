import os
import tomllib
from flask import Response

env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
if os.path.exists(env_path):
    with open(env_path, "rb") as env_file:
        for key, value in tomllib.load(env_file).items():
            if not isinstance(value, str):
                raise TypeError(f"Expected a string value for {key} in .env")
            os.environ.setdefault(key, value)

from flask import Flask, jsonify, redirect, render_template, session, url_for

from config import Config
from routes.chat_routes import chat_bp
from routes.route_routes import route_bp
from routes.shop_routes import shop_bp
from routes.auth_routes import auth_bp
from services.auth_service import init_auth_database


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    app.secret_key = app.config["SECRET_KEY"]
    app.config.setdefault("SESSION_COOKIE_HTTPONLY", True)
    app.config.setdefault("SESSION_COOKIE_SAMESITE", "Lax")

    app.register_blueprint(shop_bp)
    app.register_blueprint(route_bp)
    app.register_blueprint(chat_bp)
    app.register_blueprint(auth_bp)
    init_auth_database(app)

    @app.get("/")
    def landing():
        return render_template("landing.html")

    @app.get("/app")
    def index():
        if not session.get("user_id") and not session.get("demo_mode"):
            return redirect(url_for("auth.login", next="/app"))
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify(
            {
                "success": True,
                "status": "ok",
                "groq_configured": bool(app.config["GROQ_API_KEY"]),
                "geoapify_configured": bool(app.config["GEOAPIFY_API_KEY"]),
            }
        )

    @app.errorhandler(404)
    def not_found(_error):
        return jsonify({"success": False, "error": "Not found"}), 404

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify({"success": False, "error": "Request body is too large"}), 413

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host=os.getenv("HOST", "127.0.0.1"),
        port=int(os.getenv("PORT", "5000")),
        debug=os.getenv("FLASK_DEBUG", "0") == "1",
    )


# Google Search Engine Sitemap and Robots

BASE_URL = "https://ai-smart-kirana-finder-shrinivasmj.onrender.com"


@app.route("/sitemap.xml")
def sitemap():
    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>{BASE_URL}/</loc>
    </url>
</urlset>
"""
    return Response(xml_content, mimetype="application/xml")


@app.route("/robots.txt")
def robots():
    robots_content = f"""User-agent: *
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""
    return Response(robots_content, mimetype="text/plain")