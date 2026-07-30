from datetime import datetime, timedelta

from satellite_scheduling.preprocessing import preprocess_data


def test_preprocess_normalizes_time_filters_track_and_correlates_memory():
    base = datetime(2025, 3, 21, 10, 0, 0)
    activity_data = [
        (1, 10, base, base + timedelta(seconds=10), "", "Track", 0),
        (2, 10, base + timedelta(seconds=100), base + timedelta(seconds=110), "", "Track", 0),
        (3, 5, base + timedelta(seconds=20), base + timedelta(seconds=25), "g1", "Turn", 0),
        (4, 5, base + timedelta(seconds=30), base + timedelta(seconds=35), "g1", "Shoot", 120),
        (5, 5, base + timedelta(seconds=40), base + timedelta(seconds=45), "g1", "Remove", 0),
    ]
    contact_data = [
        (100, base, base + timedelta(seconds=20), "T-type"),
    ]

    params = preprocess_data(activity_data, contact_data, base)

    assert params["S"][1] == 1
    assert (1, "Track") in params["A"]
    assert (2, "Track") not in params["A"]
    assert (2, "Track") in params["to_remove_A"]
    assert params["C"][5] == -120


def test_preprocess_filters_contained_dtype_windows():
    base = datetime(2025, 3, 21, 10, 0, 0)
    activity_data = [
        (1, 5, base, base + timedelta(seconds=5), "g1", "Download", 0),
    ]
    contact_data = [
        (100, base, base + timedelta(seconds=100), "D-type"),
        (101, base + timedelta(seconds=10), base + timedelta(seconds=20), "D-type"),
    ]

    params = preprocess_data(activity_data, contact_data, base)

    assert 100 in params["DW"]
    assert 101 not in params["DW"]
