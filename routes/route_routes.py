from flask import Blueprint, current_app, jsonify, request

from services.osrm_service import RouteError, get_route
from utils.validators import validate_coordinates


route_bp = Blueprint("route", __name__)


@route_bp.post("/api/route")
def route():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"success": False, "error": "A JSON request body is required"}), 400

    origin = payload.get("origin")
    destination = payload.get("destination")
    if not isinstance(origin, dict) or not isinstance(destination, dict):
        return jsonify(
            {"success": False, "error": "Origin and destination coordinates are required"}
        ), 400

    try:
        origin_lat, origin_lon = validate_coordinates(
            origin.get("latitude"), origin.get("longitude")
        )
        destination_lat, destination_lon = validate_coordinates(
            destination.get("latitude"), destination.get("longitude")
        )
    except ValueError as exc:
        return jsonify({"success": False, "error": str(exc)}), 400

    try:
        result = get_route(
            origin_lat,
            origin_lon,
            destination_lat,
            destination_lon,
            current_app.config["OSRM_URL"],
            current_app.config["REQUEST_TIMEOUT"],
        )
    except RouteError as exc:
        return jsonify({"success": False, "error": str(exc)}), 503

    return jsonify({"success": True, **result})
