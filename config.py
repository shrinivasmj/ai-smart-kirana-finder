import os
import secrets


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", secrets.token_hex(16))
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
    GEOAPIFY_API_KEY = os.getenv("GEOAPIFY_API_KEY", "")
    GEOAPIFY_URL = os.getenv(
        "GEOAPIFY_URL", "https://api.geoapify.com/v2/places"
    )
    OVERPASS_URL = os.getenv(
        "OVERPASS_URL", "https://overpass-api.de/api/interpreter"
    )
    OVERPASS_FALLBACK_URLS = [
        url.strip()
        for url in os.getenv(
            "OVERPASS_FALLBACK_URLS",
            "https://overpass.osm.ch/api/interpreter",
        ).split(",")
        if url.strip()
    ]
    OSRM_URL = os.getenv(
        "OSRM_URL", "https://router.project-osrm.org"
    )
    REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT", "25"))
    MAX_CONTENT_LENGTH = 64 * 1024
    DEFAULT_RADIUS_M = int(os.getenv("DEFAULT_RADIUS_M", "1500"))
    MAX_RADIUS_M = int(os.getenv("MAX_RADIUS_M", "10000"))
