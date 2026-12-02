from datetime import datetime, timedelta

import pytest

from sample_store.alarms import ALARM_AFTER, Alarm, acknowledge, raise_alarm, unacknowledged
from sample_store.excursions import Excursion, excursions
from sample_store.readings import Reading

NOW = datetime(2026, 12, 1, 9, 0)
WARM = Excursion("F1", NOW, None, -55.0)
WARM2 = Excursion("F2", NOW, None, -55.0)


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


def test_an_acknowledgement_strips_spaces_around_the_persons_name():
    held = acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), "  Dana ", NOW + ALARM_AFTER)
    assert held.acknowledged_by == "Dana"


def test_unacknowledged_returns_only_the_unacknowledged_alarms_ac1():
    ack = acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), "sam", NOW + ALARM_AFTER)
    unack_f1 = Alarm(WARM, NOW + ALARM_AFTER + timedelta(minutes=1))
    unack_f2 = raise_alarm(WARM2, NOW + ALARM_AFTER)

    result = unacknowledged([ack, unack_f1, unack_f2])

    assert ack not in result
    assert unack_f1 in result
    assert unack_f2 in result
    assert len(result) == 2


def test_unacknowledged_orders_oldest_raised_first_ac2():
    older = Alarm(WARM, NOW + ALARM_AFTER)
    newer = Alarm(WARM2, NOW + ALARM_AFTER + timedelta(minutes=10))

    result = unacknowledged([newer, older])

    assert result == [older, newer]


def test_unacknowledged_breaks_a_tied_raised_at_by_freezer_ac2():
    f2_alarm = Alarm(WARM2, NOW + ALARM_AFTER)
    f1_alarm = Alarm(WARM, NOW + ALARM_AFTER)

    result = unacknowledged([f2_alarm, f1_alarm])

    assert result == [f1_alarm, f2_alarm]


def test_unacknowledged_excludes_an_acknowledged_alarm_ac3():
    ack = acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), "sam", NOW + ALARM_AFTER)
    unack = raise_alarm(WARM2, NOW + ALARM_AFTER)

    result = unacknowledged([ack, unack])

    assert result == [unack]


def test_unacknowledged_filtered_by_freezer_returns_only_that_freezers_alarms_ac4():
    f1_older = Alarm(WARM, NOW + ALARM_AFTER)
    f1_newer = Alarm(WARM, NOW + ALARM_AFTER + timedelta(minutes=5))
    f2_alarm = Alarm(WARM2, NOW + ALARM_AFTER)

    result = unacknowledged([f1_newer, f2_alarm, f1_older], freezer="F1")

    assert result == [f1_older, f1_newer]


def test_unacknowledged_filtered_by_an_unmentioned_freezer_is_empty_ac5():
    alarms = [Alarm(WARM, NOW + ALARM_AFTER)]

    assert unacknowledged(alarms, freezer="F9") == []


def test_unacknowledged_filtered_by_a_freezer_whose_only_alarm_is_acknowledged_is_empty_ac5():
    ack = acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), "sam", NOW + ALARM_AFTER)

    assert unacknowledged([ack], freezer="F1") == []


def test_unacknowledged_does_not_change_any_alarms_fields_ac6():
    ack = acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), "sam", NOW + ALARM_AFTER)
    unack = raise_alarm(WARM2, NOW + ALARM_AFTER)
    alarms = [ack, unack]
    before = [(a.excursion, a.raised_at, a.acknowledged_by, a.acknowledged_at) for a in alarms]

    unacknowledged(alarms)

    after = [(a.excursion, a.raised_at, a.acknowledged_by, a.acknowledged_at) for a in alarms]
    assert after == before


def test_unacknowledged_does_not_mutate_or_reorder_the_input_list_ac6():
    newest = Alarm(WARM, NOW + ALARM_AFTER + timedelta(minutes=20))
    oldest = Alarm(WARM2, NOW + ALARM_AFTER)
    middle = Alarm(WARM, NOW + ALARM_AFTER + timedelta(minutes=10))
    alarms = [newest, oldest, middle]
    before = list(alarms)

    result = unacknowledged(alarms)

    assert alarms == before
    assert result is not alarms
    assert result == [oldest, middle, newest]


def test_unacknowledged_rejects_a_blank_freezer_ac7():
    with pytest.raises(ValueError, match="a freezer is needed"):
        unacknowledged([], freezer="")
    with pytest.raises(ValueError, match="a freezer is needed"):
        unacknowledged([], freezer="   ")
    with pytest.raises(ValueError, match="a freezer is needed"):
        unacknowledged([Alarm(WARM, NOW + ALARM_AFTER)], freezer="   ")


def test_unacknowledged_returns_no_alarms_for_an_empty_list_hld_edge_case():
    assert unacknowledged([]) == []


def test_unacknowledged_returns_no_alarms_when_all_are_acknowledged_hld_edge_case():
    ack1 = acknowledge(raise_alarm(WARM, NOW + ALARM_AFTER), "sam", NOW + ALARM_AFTER)
    ack2 = acknowledge(raise_alarm(WARM2, NOW + ALARM_AFTER), "lee", NOW + ALARM_AFTER)

    assert unacknowledged([ack1, ack2]) == []


def test_raising_acknowledging_and_listing_alarms_agree_across_two_freezers_ac1_ac3_ac4():
    excursion_f1 = Excursion("F1", NOW, None, -55.0)
    excursion_f2 = Excursion("F2", NOW + timedelta(minutes=5), None, -55.0)
    later = NOW + ALARM_AFTER + timedelta(minutes=5)

    alarm_f1 = raise_alarm(excursion_f1, later)
    alarm_f2 = raise_alarm(excursion_f2, later)
    ack_f1 = acknowledge(alarm_f1, "sam", later)

    result_all = unacknowledged([ack_f1, alarm_f2])
    result_f2 = unacknowledged([ack_f1, alarm_f2], freezer="F2")

    assert result_all == [alarm_f2]
    assert result_f2 == [alarm_f2]


def test_shift_change_lists_unacknowledged_alarms_oldest_first_end_to_end_ac1_ac2_ac4_ac5():
    limit = -50.0
    readings = [
        Reading("F1", -45.0, NOW),
        Reading("F1", -45.0, NOW + timedelta(minutes=15)),
        Reading("F2", -45.0, NOW + timedelta(minutes=5)),
        Reading("F2", -45.0, NOW + timedelta(minutes=20)),
    ]

    excursion_f1 = excursions(readings, "F1", limit)[0]
    excursion_f2 = excursions(readings, "F2", limit)[0]
    later = NOW + ALARM_AFTER + timedelta(minutes=5)

    alarm_f1 = raise_alarm(excursion_f1, later)
    alarm_f2 = raise_alarm(excursion_f2, later)
    ack_f1 = acknowledge(alarm_f1, "sam", later)

    result_all = unacknowledged([ack_f1, alarm_f2])
    result_f2 = unacknowledged([ack_f1, alarm_f2], freezer="F2")
    result_f9 = unacknowledged([ack_f1, alarm_f2], freezer="F9")

    assert result_all == [alarm_f2]
    assert result_f2 == [alarm_f2]
    assert result_f9 == []
