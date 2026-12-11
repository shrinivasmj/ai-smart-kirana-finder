from unittest.mock import Mock

import pytest
import requests

from services.geoapify_service import GeoapifyError, search_grocery_places
from utils.shop_processor import process_geoapify_features


def test_search_uses_api_key_header_and_radius_filter(monkeypatch):
    response = Mock()
    response.raise_for_status.return_value = None
    response.json.return_value = {"features": [{"type": "Feature"}]}
    call = {}

    def fake_get(url, **kwargs):
        call["url"] = url
        call.update(kwargs)
        return response

    monkeypatch.setattr("services.geoapify_service.requests.get", fake_get)

    result = search_grocery_places(
        12.9716,
        77.5946,
        1500,
        "test-key",
        "https://api.example/places",
        5,
    )

    assert result == [{"type": "Feature"}]
    assert call["headers"]["x-api-key"] == "test-key"
    assert call["params"]["filter"] == "circle:77.5946,12.9716,1500"
    assert "commercial.supermarket" in call["params"]["categories"]


def test_search_requires_key():
    with pytest.raises(GeoapifyError, match="GEOAPIFY_API_KEY"):
        search_grocery_places(
            12.9716,
            77.5946,
            1500,
            "",
            "https://api.example/places",
            5,
        )


def test_search_translates_authentication_and_rate_limit_errors(monkeypatch):
    response = Mock()
    response.status_code = 401
    response.raise_for_status.side_effect = requests.HTTPError(response=response)
    monkeypatch.setattr(
        "services.geoapify_service.requests.get",
        lambda *_args, **_kwargs: response,
    )

    with pytest.raises(GeoapifyError, match="rejected the API key"):
        search_grocery_places(
            12.9716,
            77.5946,
            1500,
            "bad-key",
            "https://api.example/places",
            5,
        )


def test_process_geoapify_features_normalizes_and_sorts():
    features = [
        {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [77.6000, 12.9800]},
            "properties": {
                "place_id": "far",
                "name": "Far Store",
                "categories": ["commercial.supermarket"],
                "formatted": "Far Street",
                "datasource": {"raw": {}},
            },
        },
        {
            "type": "Feature",
            "geometry": {"type": "Point", "coordinates": [77.5950, 12.9720]},
            "properties": {
                "place_id": "near",
                "categories": ["commercial.convenience"],
                "address_line1": "Near Street",
                "datasource": {"raw": {}},
            },
        },
    ]

    shops = process_geoapify_features(features, 12.9716, 77.5946)

    assert [shop["shop_id"] for shop in shops] == ["near", "far"]
    assert shops[0]["name"] == "Unnamed shop"
    assert shops[0]["category"] == "convenience"
    assert shops[0]["address"] == "Near Street"
    assert shops[0]["provider"] == "geoapify"
