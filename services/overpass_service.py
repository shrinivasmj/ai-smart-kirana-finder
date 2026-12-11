import requests


class OverpassError(Exception):
    pass


def search_grocery_shops(
    latitude, longitude, radius, endpoint, timeout, fallback_endpoints=None
):
    query = f"""
[out:json][timeout:25];
(
  node(around:{int(radius)},{float(latitude)},{float(longitude)})["shop"~"^(convenience|supermarket|general|grocery)$"];
  way(around:{int(radius)},{float(latitude)},{float(longitude)})["shop"~"^(convenience|supermarket|general|grocery)$"];
  relation(around:{int(radius)},{float(latitude)},{float(longitude)})["shop"~"^(convenience|supermarket|general|grocery)$"];
);
out center tags;
"""
    endpoints = []
    for candidate in [endpoint, *(fallback_endpoints or [])]:
        candidate = candidate.rstrip("/")
        if candidate and candidate not in endpoints:
            endpoints.append(candidate)

    last_error = None
    for candidate in endpoints:
        try:
            response = requests.post(
                candidate,
                data={"data": query},
                headers={"User-Agent": "AI-Smart-Kirana-Finder/1.0"},
                timeout=timeout,
            )
            response.raise_for_status()
            payload = response.json()
            if not isinstance(payload, dict) or not isinstance(payload.get("elements"), list):
                raise ValueError("Overpass returned an invalid response")
            return payload["elements"]
        except (requests.RequestException, ValueError) as exc:
            last_error = exc

    raise OverpassError(
        "Nearby shop search is temporarily unavailable. Please try again shortly."
    ) from last_error
