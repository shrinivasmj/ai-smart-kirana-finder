from unittest.mock import Mock

import requests

from services.overpass_service import OverpassError, search_grocery_shops


def test_search_uses_fallback_when_primary_fails(monkeypatch):
    success = Mock()
    success.raise_for_status.return_value = None
    success.json.return_value = {"elements": [{"type": "node", "id": 1}]}
    calls = []

    def fake_post(url, **_kwargs):
        calls.append(url)
        if url == "https://primary.example/interpreter":
            raise requests.Timeout("primary timed out")
        return success

    monkeypatch.setattr("services.overpass_service.requests.post", fake_post)

    result = search_grocery_shops(
        12.9716,
        77.5946,
        1500,
        "https://primary.example/interpreter",
        1,
        ["https://backup.example/interpreter"],
    )

    assert result == [{"type": "node", "id": 1}]
    assert calls == [
        "https://primary.example/interpreter",
        "https://backup.example/interpreter",
    ]


def test_search_reports_error_when_all_endpoints_fail(monkeypatch):
    def fake_post(_url, **_kwargs):
        raise requests.ConnectionError("unavailable")

    monkeypatch.setattr("services.overpass_service.requests.post", fake_post)

    try:
        search_grocery_shops(
            12.9716,
            77.5946,
            1500,
            "https://primary.example/interpreter",
            1,
            ["https://backup.example/interpreter"],
        )
    except OverpassError as error:
        assert "temporarily unavailable" in str(error)
    else:
        raise AssertionError("Expected OverpassError")
