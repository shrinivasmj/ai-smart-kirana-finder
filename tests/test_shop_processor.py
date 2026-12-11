from utils.shop_processor import process_shop_elements


def test_processes_way_center_and_sorts_nearest_first():
    elements = [
        {
            "type": "way",
            "id": 20,
            "center": {"lat": 12.9800, "lon": 77.6000},
            "tags": {"shop": "supermarket", "name": "Farther Store"},
        },
        {
            "type": "node",
            "id": 10,
            "lat": 12.9720,
            "lon": 77.5950,
            "tags": {"shop": "convenience", "name": "Nearby Store"},
        },
    ]

    shops = process_shop_elements(elements, 12.9716, 77.5946)

    assert shops[0]["name"] == "Nearby Store"
    assert shops[0]["osm_type"] == "node"
    assert shops[1]["osm_type"] == "way"


def test_missing_name_and_address_are_safe():
    elements = [{
        "type": "node",
        "id": 11,
        "lat": 12.9716,
        "lon": 77.5946,
        "tags": {"shop": "grocery"},
    }]

    shop = process_shop_elements(elements, 12.9716, 77.5946)[0]

    assert shop["name"] == "Unnamed shop"
    assert shop["address"] is None
    assert shop["distance_m"] == 0


def test_duplicate_and_invalid_elements_are_removed():
    elements = [
        {
            "type": "node",
            "id": 1,
            "lat": 12.9716,
            "lon": 77.5946,
            "tags": {"shop": "convenience"},
        },
        {
            "type": "node",
            "id": 1,
            "lat": 12.9716,
            "lon": 77.5946,
            "tags": {"shop": "convenience"},
        },
        {
            "type": "node",
            "id": 2,
            "lat": "invalid",
            "lon": 77.5946,
            "tags": {"shop": "convenience"},
        },
    ]

    shops = process_shop_elements(elements, 12.9716, 77.5946)
    assert len(shops) == 1
