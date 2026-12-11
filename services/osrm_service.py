import requests


class RouteError(Exception):
    pass


def get_route(origin_lat, origin_lon, destination_lat, destination_lon, endpoint, timeout):
    url = (
        f"{endpoint.rstrip('/')}/route/v1/driving/"
        f"{float(origin_lon)},{float(origin_lat)};"
        f"{float(destination_lon)},{float(destination_lat)}"
    )
    params = {
        "overview": "full",
        "geometries": "geojson",
        "steps": "true",
    }

    try:
        response = requests.get(
            url,
            params=params,
            headers={"User-Agent": "AI-Smart-Kirana-Finder/1.0"},
            timeout=timeout,
        )
        response.raise_for_status()
        payload = response.json()
    except requests.Timeout as exc:
        raise RouteError("The routing service timed out") from exc
    except requests.RequestException as exc:
        raise RouteError("The routing service is unavailable") from exc
    except ValueError as exc:
        raise RouteError("The routing service returned an invalid response") from exc

    if payload.get("code") != "Ok" or not payload.get("routes"):
        raise RouteError("No route was found for this destination")

    route = payload["routes"][0]
    geometry = route.get("geometry")
    if not isinstance(geometry, dict) or geometry.get("type") != "LineString":
        raise RouteError("The routing service returned invalid route geometry")

    return {
        "distance_m": round(float(route.get("distance", 0))),
        "duration_s": round(float(route.get("duration", 0))),
        "geometry": geometry,
    }
