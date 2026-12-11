from flask import Blueprint, current_app, jsonify, request

from services.geoapify_service import GeoapifyError, search_grocery_places
from utils.shop_processor import process_geoapify_features
from utils.validators import validate_coordinates, validate_radius


shop_bp = Blueprint("shops", __name__)


@shop_bp.post("/api/shops/nearby")
def nearby_shops():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"success": False, "error": "A JSON request body is required"}), 400

    try:
        latitude, longitude = validate_coordinates(
            payload.get("latitude"), payload.get("longitude")
        )
        radius = validate_radius(
            payload.get("radius", current_app.config["DEFAULT_RADIUS_M"])
        )
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400

    try:
        features = search_grocery_places(
            latitude,
            longitude,
            radius,
            current_app.config["GEOAPIFY_API_KEY"],
            current_app.config["GEOAPIFY_URL"],
            current_app.config["REQUEST_TIMEOUT"],
        )
    except GeoapifyError as exc:
        return jsonify({"success": False, "error": str(exc)}), 503

    shops = process_geoapify_features(features, latitude, longitude)
    return jsonify(
        {
            "success": True,
            "count": len(shops),
            "radius_m": radius,
            "shops": shops,
        }
    )
