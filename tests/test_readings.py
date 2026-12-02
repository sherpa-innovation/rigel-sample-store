from datetime import datetime, timedelta

from sample_store.readings import Reading, latest, of_freezer

NOW = datetime(2026, 12, 1, 9, 0)


def test_one_freezers_readings_come_oldest_first():
    new, old = Reading("F1", -80.0, NOW), Reading("F1", -79.0, NOW - timedelta(minutes=5))
    assert of_freezer([new, Reading("F2", -20.0, NOW), old], "F1") == [old, new]


def test_the_latest_reading_is_the_newest_or_none():
    new, old = Reading("F1", -80.0, NOW), Reading("F1", -79.0, NOW - timedelta(minutes=5))
    assert latest([new, old], "F1") == new
    assert latest([new, old], "F2") is None
