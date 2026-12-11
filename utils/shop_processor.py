from services.distance_service import haversine_distance_m


GROCERY_CATEGORIES = {"convenience", "supermarket", "general", "grocery"}


def get_element_coordinates(element):
    if element.get("type") == "node":
        latitude = element.get("lat")
        longitude = element.get("lon")
    else:
        center = element.get("center") or {}
        latitude = center.get("lat")
        longitude = center.get("lon")

    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        return None

    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        return None
    return latitude, longitude


def get_address(tags):
    address_parts = []
    for key in (
        "addr:housenumber",
        "addr:street",
        "addr:city",
        "addr:postcode",
    ):
        value = tags.get(key)
        if value:
            address_parts.append(value.strip())
    if address_parts:
        return ", ".join(address_parts)
    return tags.get("address") or None


def process_shop_elements(elements, user_latitude, user_longitude):
    shops = []
    seen = set()

    for element in elements:
        if not isinstance(element, dict):
            continue

        tags = element.get("tags")
        if not isinstance(tags, dict):
            tags = {}

        category = str(tags.get("shop", "")).lower().strip()
        if category not in GROCERY_CATEGORIES:
            continue

        coordinates = get_element_coordinates(element)
        if coordinates is None:
            continue
        latitude, longitude = coordinates

        osm_type = element.get("type")
        osm_id = element.get("id")
        if osm_type not in {"node", "way", "relation"} or osm_id is None:
            continue

        deduplication_key = (osm_type, str(osm_id))
        if deduplication_key in seen:
            continue
        seen.add(deduplication_key)

        distance = haversine_distance_m(
            user_latitude, user_longitude, latitude, longitude
        )
        shops.append(
            {
                "osm_type": osm_type,
                "osm_id": osm_id,
                "name": tags.get("name") or "Unnamed shop",
                "category": category,
                "latitude": latitude,
                "longitude": longitude,
                "address": get_address(tags),
                "opening_hours": tags.get("opening_hours") or None,
                "phone": tags.get("phone") or tags.get("contact:phone") or None,
                "distance_m": round(distance),
            }
        )

    shops.sort(key=lambda shop: (shop["distance_m"], shop["name"].lower()))
    return shops


def process_geoapify_features(features, user_latitude, user_longitude):
    shops = []
    seen = set()

    for feature in features:
        if not isinstance(feature, dict):
            continue

        properties = feature.get("properties")
        if not isinstance(properties, dict):
            continue

        geometry = feature.get("geometry")
        coordinates = geometry.get("coordinates") if isinstance(geometry, dict) else None
        latitude = properties.get("lat")
        longitude = properties.get("lon")
        if (latitude is None or longitude is None) and isinstance(coordinates, list) and len(coordinates) >= 2:
            longitude, latitude = coordinates[:2]

        try:
            latitude = float(latitude)
            longitude = float(longitude)
        except (TypeError, ValueError):
            continue

        if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
            continue

        datasource = properties.get("datasource")
        if not isinstance(datasource, dict):
            datasource = {}
        raw_tags = datasource.get("raw")
        if not isinstance(raw_tags, dict):
            raw_tags = {}

        categories = properties.get("categories")
        if not isinstance(categories, list):
            categories = []

        raw_category = str(raw_tags.get("shop", "")).lower().strip()
        if raw_category not in GROCERY_CATEGORIES:
            if "commercial.supermarket" in categories:
                raw_category = "supermarket"
            elif "commercial.convenience" in categories:
                raw_category = "convenience"
            elif "commercial.food_and_drink" in categories:
                raw_category = "grocery"
            else:
                continue

        place_id = properties.get("place_id")
        if not place_id:
            place_id = raw_tags.get("osm_id") or raw_tags.get("id")
        if place_id is None:
            continue

        shop_id = str(place_id)
        if shop_id in seen:
            continue
        seen.add(shop_id)

        address = properties.get("formatted")
        if not address:
            address_parts = [
                properties.get("address_line1"),
                properties.get("address_line2"),
            ]
            address = ", ".join(part for part in address_parts if part) or None

        contact = properties.get("contact")
        if not isinstance(contact, dict):
            contact = {}

        osm_type = raw_tags.get("osm_type") or "geoapify"
        osm_id = raw_tags.get("osm_id") or shop_id
        distance = haversine_distance_m(
            user_latitude, user_longitude, latitude, longitude
        )
        shops.append(
            {
                "provider": "geoapify",
                "shop_id": shop_id,
                "osm_type": osm_type,
                "osm_id": osm_id,
                "name": properties.get("name") or "Unnamed shop",
                "category": raw_category,
                "latitude": latitude,
                "longitude": longitude,
                "address": address,
                "opening_hours": properties.get("opening_hours")
                or raw_tags.get("opening_hours")
                or None,
                "phone": properties.get("phone")
                or contact.get("phone")
                or raw_tags.get("phone")
                or raw_tags.get("contact:phone")
                or None,
                "distance_m": round(distance),
            }
        )

    shops.sort(key=lambda shop: (shop["distance_m"], shop["name"].lower()))
    return shops
