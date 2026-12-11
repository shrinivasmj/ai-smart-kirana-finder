from services.distance_service import haversine_distance_m


def test_haversine_same_point_is_zero():
    assert haversine_distance_m(12.9716, 77.5946, 12.9716, 77.5946) == 0


def test_haversine_known_bengaluru_points():
    distance = haversine_distance_m(12.9716, 77.5946, 12.9720, 77.5950)
    assert 50 <= distance <= 70
