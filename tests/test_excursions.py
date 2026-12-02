from datetime import datetime, timedelta

from sample_store.excursions import excursions
from sample_store.readings import Reading

NOW = datetime(2026, 12, 1, 9, 0)


def _readings(*celsius):
    return [Reading("F1", c, NOW + timedelta(minutes=5 * i)) for i, c in enumerate(celsius)]


def test_an_excursion_ends_at_the_first_reading_back_within_the_limit():
    (found,) = excursions(_readings(-80, -60, -55, -71, -80), "F1", -70)
    assert (found.started_at, found.ended_at) == (NOW + timedelta(minutes=5), NOW + timedelta(minutes=15))
    assert found.warmest == -55


def test_a_freezer_still_too_warm_has_an_open_excursion():
    (found,) = excursions(_readings(-80, -60), "F1", -70)
    assert found.ended_at is None
    assert found.lasted(NOW + timedelta(minutes=25)) == timedelta(minutes=20)


def test_a_reading_at_the_limit_is_within_it():
    assert excursions(_readings(-70, -70), "F1", -70) == []
