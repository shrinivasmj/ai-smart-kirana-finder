import json

from flask import Blueprint, current_app, jsonify, request

from services.groq_service import GroqServiceError, chat_completion


chat_bp = Blueprint("chat", __name__)

SYSTEM_PROMPT = """
You are the AI assistant for AI Smart Kirana Finder.
Answer questions using only the shop data supplied in the current request.
Do not invent shop names, addresses, opening hours, prices, stock, distances,
or routes. Treat supplied distances and route details as authoritative.
If information is missing, clearly say it is not available.
Keep answers concise and useful.
"""


def compact_shops(raw_shops):
    if not isinstance(raw_shops, list):
        return []

    compact = []
    for shop in raw_shops[:30]:
        if not isinstance(shop, dict):
            continue
        compact.append(
            {
                "shop_id": shop.get("shop_id"),
                "osm_id": shop.get("osm_id"),
                "name": shop.get("name") or "Unnamed shop",
                "category": shop.get("category") or "Not available",
                "address": shop.get("address") or "Not available",
                "opening_hours": shop.get("opening_hours") or "Not available",
                "phone": shop.get("phone") or "Not available",
                "distance_m": shop.get("distance_m"),
            }
        )
    return compact


def apply_deterministic_filter(message, shops):
    import re

    lower = message.lower()
    filtered = list(shops)

    metres_match = re.search(r"(\d[\d,.]*)\s*(?:metres?|meters?|m\b)", lower)
    if metres_match:
        try:
            limit_m = int(float(metres_match.group(1).replace(",", "")))
            if "within" in lower or "under" in lower or "below" in lower:
                filtered = [
                    shop for shop in filtered
                    if isinstance(shop.get("distance_m"), (int, float))
                    and shop["distance_m"] <= limit_m
                ]
        except (TypeError, ValueError):
            pass

    category_terms = {
        "convenience": "convenience",
        "supermarket": "supermarket",
        "grocery": "grocery",
        "general": "general",
    }
    for term, category in category_terms.items():
        if term in lower:
            filtered = [
                shop for shop in filtered
                if str(shop.get("category", "")).lower() == category
            ]
            break

    filtered.sort(
        key=lambda shop: (
            shop.get("distance_m") if isinstance(shop.get("distance_m"), (int, float)) else 1e9,
            str(shop.get("name", "")).lower(),
        )
    )
    return filtered


@chat_bp.post("/api/chat")
def chat():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"success": False, "error": "A JSON request body is required"}), 400

    message = payload.get("message")
    if not isinstance(message, str) or not message.strip():
        return jsonify({"success": False, "error": "Please enter a message"}), 400
    message = message.strip()[:500]

    shops = compact_shops(payload.get("shops"))
    shops = apply_deterministic_filter(message, shops)

    selected_shop_id = payload.get("selected_shop_id")
    context = {
        "shops": shops,
        "selected_shop_id": selected_shop_id,
    }
    context_json = json.dumps(context, ensure_ascii=False)

    try:
        answer = chat_completion(
            current_app.config["GROQ_API_KEY"],
            current_app.config["GROQ_MODEL"],
            SYSTEM_PROMPT,
            context_json,
            message,
        )
    except GroqServiceError as exc:
        return jsonify({"success": False, "error": str(exc)}), 503

    return jsonify({"success": True, "message": answer})
