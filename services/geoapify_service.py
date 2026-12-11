import requests


class GeoapifyError(Exception):
    pass


GROCERY_CATEGORIES = (
    "commercial.supermarket",
    "commercial.convenience",
    "commercial.food_and_drink",
)


def search_grocery_places(latitude, longitude, radius, api_key, endpoint, timeout):
    if not api_key:
        raise GeoapifyError(
            "Geoapify is not configured. Add GEOAPIFY_API_KEY to the project .env file."
        )

    params = {
        "categories": ",".join(GROCERY_CATEGORIES),
        "filter": f"circle:{float(longitude)},{float(latitude)},{int(radius)}",
        "bias": f"proximity:{float(longitude)},{float(latitude)}",
        "limit": 100,
        "lang": "en",
    }

    try:
        response = requests.get(
            endpoint,
            params=params,
            headers={
                "x-api-key": api_key,
                "Accept": "application/json",
                "User-Agent": "AI-Smart-Kirana-Finder/1.0",
            },
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.Timeout as exc:
        raise GeoapifyError("Geoapify search timed out. Please try again.") from exc
    except requests.HTTPError as exc:
        status_code = exc.response.status_code if exc.response is not None else None
        if status_code in (401, 403):
            message = "Geoapify rejected the API key. Check GEOAPIFY_API_KEY in .env."
        elif status_code == 429:
            message = "Geoapify request limit reached. Please try again later."
        else:
            message = "Geoapify search is temporarily unavailable."
        raise GeoapifyError(message) from exc
    except ValueError as exc:
        raise GeoapifyError("Geoapify returned an invalid response.") from exc
    except requests.RequestException as exc:
        raise GeoapifyError("Could not connect to Geoapify. Check your connection.") from exc

    features = payload.get("features") if isinstance(payload, dict) else None
    if not isinstance(features, list):
        raise GeoapifyError("Geoapify returned an invalid places response.")
    return features
