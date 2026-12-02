from datetime import datetime, timedelta

import pytest

from sample_store.alarms import ALARM_AFTER, acknowledge, raise_alarm
from sample_store.excursions import Excursion

NOW = datetime(2026, 12, 1, 9, 0)
WARM = Excursion("F1", NOW, None, -55.0)


def test_a_short_excursion_raises_no_alarm():
    assert raise_alarm(WARM, NOW + ALARM_AFTER - timedelta(seconds=1)) is None
    assert raise_alarm(WARM, NOW + ALARM_AFTER).excursion == WARM


def test_an_alarm_is_acknowledged_once():
    held = acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), "sam", NOW + ALARM_AFTER)
    assert held.acknowledged_by == "sam"
    with pytest.raises(ValueError, match="already acknowledged by sam"):
        acknowledge(held, "lee", NOW + ALARM_AFTER)


def test_an_acknowledgement_needs_a_person():
    with pytest.raises(ValueError):
        acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), " ", NOW + ALARM_AFTER)
