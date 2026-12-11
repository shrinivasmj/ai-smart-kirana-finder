from flask import current_app


def validate_coordinates(latitude, longitude):
    try:
        latitude = float(latitude)
        longitude = float(longitude)
    except (TypeError, ValueError):
        raise ValueError("Latitude and longitude must be valid numbers")

    if not -90 <= latitude <= 90 or not -180 <= longitude <= 180:
        raise ValueError("Coordinates are outside the valid geographic range")
    return latitude, longitude


def validate_radius(radius):
    try:
        radius = int(radius)
    except (TypeError, ValueError):
        raise ValueError("Radius must be a whole number")

    maximum = int(current_app.config["MAX_RADIUS_M"])
    if not 100 <= radius <= maximum:
        raise ValueError(f"Radius must be between 100 and {maximum} metres")
    return radius
