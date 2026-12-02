from datetime import date, datetime, timedelta

from sample_store.too_warm import TooWarmTotal, too_warm_report

from sample_store.excursions import Excursion, excursions
from sample_store.readings import Reading


def test_one_freezer_sums_two_excursions_overlapping_the_day_including_one_crossing_midnight_ac1():
    day = date(2026, 12, 1)
    excursion_a = Excursion("F1", datetime(2026, 11, 30, 23, 0), datetime(2026, 12, 1, 1, 0), -55.0)
    excursion_b = Excursion("F1", datetime(2026, 12, 1, 10, 0), datetime(2026, 12, 1, 12, 0), -55.0)
    now = datetime(2026, 12, 1, 13, 0)

    result = too_warm_report([excursion_a, excursion_b], day, now)

    assert result == [TooWarmTotal("F1", timedelta(hours=3))]


def test_an_open_excursion_counts_up_to_now_within_the_reported_day_ac2():
    day = date(2026, 12, 1)
    excursion = Excursion("F1", datetime(2026, 12, 1, 20, 0), None, -55.0)
    now = datetime(2026, 12, 1, 22, 30)

    result = too_warm_report([excursion], day, now)

    assert result == [TooWarmTotal("F1", timedelta(hours=2, minutes=30))]


def test_an_open_excursion_is_capped_at_day_end_when_now_is_on_a_later_day_ac2():
    day = date(2026, 12, 1)
    excursion = Excursion("F1", datetime(2026, 12, 1, 20, 0), None, -55.0)
    now = datetime(2026, 12, 3, 8, 0)

    result = too_warm_report([excursion], day, now)

    assert result == [TooWarmTotal("F1", timedelta(hours=4))]


def test_freezers_are_ranked_by_descending_total_too_warm_time_ac3():
    day = date(2026, 12, 1)
    f1_excursion = Excursion("F1", datetime(2026, 12, 1, 10, 0), datetime(2026, 12, 1, 12, 0), -55.0)
    f2_excursion = Excursion("F2", datetime(2026, 12, 1, 1, 0), datetime(2026, 12, 1, 6, 0), -55.0)
    now = datetime(2026, 12, 1, 23, 0)

    result = too_warm_report([f1_excursion, f2_excursion], day, now)

    assert result == [TooWarmTotal("F2", timedelta(hours=5)), TooWarmTotal("F1", timedelta(hours=2))]


def test_freezers_with_equal_totals_are_ranked_by_freezer_name_ac3():
    day = date(2026, 12, 1)
    f2_excursion = Excursion("F2", datetime(2026, 12, 1, 1, 0), datetime(2026, 12, 1, 4, 0), -55.0)
    f1_excursion = Excursion("F1", datetime(2026, 12, 1, 10, 0), datetime(2026, 12, 1, 13, 0), -55.0)
    now = datetime(2026, 12, 1, 23, 0)

    result = too_warm_report([f2_excursion, f1_excursion], day, now)

    assert result == [TooWarmTotal("F1", timedelta(hours=3)), TooWarmTotal("F2", timedelta(hours=3))]


def test_a_freezer_whose_only_excursion_is_on_a_different_day_is_omitted_ac4():
    day = date(2026, 12, 1)
    excursion = Excursion("F1", datetime(2026, 12, 2, 1, 0), datetime(2026, 12, 2, 3, 0), -55.0)
    now = datetime(2026, 12, 2, 4, 0)

    assert too_warm_report([excursion], day, now) == []


def test_an_excursion_ending_exactly_at_midnight_contributes_nothing_to_that_day_ac1_ac4():
    day = date(2026, 12, 1)
    excursion = Excursion("F1", datetime(2026, 11, 30, 22, 0), datetime(2026, 12, 1, 0, 0), -55.0)
    now = datetime(2026, 12, 1, 1, 0)

    assert too_warm_report([excursion], day, now) == []


def test_an_excursion_starting_exactly_at_the_next_midnight_contributes_nothing_to_the_day_before_ac1_ac4():
    day = date(2026, 12, 1)
    excursion = Excursion("F1", datetime(2026, 12, 2, 0, 0), datetime(2026, 12, 2, 2, 0), -55.0)
    now = datetime(2026, 12, 2, 3, 0)

    assert too_warm_report([excursion], day, now) == []


def test_an_empty_excursions_list_returns_no_freezers_ac5():
    day = date(2026, 12, 1)
    now = datetime(2026, 12, 1, 12, 0)

    assert too_warm_report([], day, now) == []


def test_excursions_that_never_overlap_the_day_return_no_freezers_ac5():
    day = date(2026, 12, 1)
    f1_excursion = Excursion("F1", datetime(2026, 12, 2, 1, 0), datetime(2026, 12, 2, 3, 0), -55.0)
    f2_excursion = Excursion("F2", datetime(2026, 11, 30, 1, 0), datetime(2026, 11, 30, 3, 0), -55.0)
    now = datetime(2026, 12, 2, 4, 0)

    assert too_warm_report([f1_excursion, f2_excursion], day, now) == []


def test_too_warm_report_does_not_mutate_or_reorder_the_input_excursions_ac6():
    day = date(2026, 12, 1)
    f2_excursion = Excursion("F2", datetime(2026, 12, 1, 1, 0), datetime(2026, 12, 1, 3, 0), -55.0)
    f1_excursion = Excursion("F1", datetime(2026, 12, 1, 10, 0), datetime(2026, 12, 1, 12, 0), -55.0)
    excursions_list = [f2_excursion, f1_excursion]
    before = list(excursions_list)
    now = datetime(2026, 12, 1, 23, 0)

    result = too_warm_report(excursions_list, day, now)

    assert excursions_list == before
    assert result is not excursions_list


def test_too_warm_report_totals_reflect_only_the_excursions_passed_to_that_call_ac6():
    day = date(2026, 12, 1)
    now = datetime(2026, 12, 1, 23, 0)
    first_call = [Excursion("F1", datetime(2026, 12, 1, 1, 0), datetime(2026, 12, 1, 2, 0), -55.0)]
    second_call = [Excursion("F1", datetime(2026, 12, 1, 5, 0), datetime(2026, 12, 1, 6, 0), -55.0)]

    result_1 = too_warm_report(first_call, day, now)
    result_2 = too_warm_report(second_call, day, now)

    assert result_1 == [TooWarmTotal("F1", timedelta(hours=1))]
    assert result_2 == [TooWarmTotal("F1", timedelta(hours=1))]


def test_excursions_from_readings_feed_too_warm_report_across_a_midnight_boundary_ac1_ac6():
    limit = -50.0
    day = date(2026, 12, 1)
    readings = [
        Reading("F1", -45.0, datetime(2026, 11, 30, 23, 0)),
        Reading("F1", -45.0, datetime(2026, 12, 1, 1, 0)),
        Reading("F1", -55.0, datetime(2026, 12, 1, 2, 0)),
        Reading("F2", -45.0, datetime(2026, 12, 1, 2, 0)),
        Reading("F2", -45.0, datetime(2026, 12, 1, 3, 59)),
        Reading("F2", -55.0, datetime(2026, 12, 1, 4, 0)),
    ]
    now = datetime(2026, 12, 1, 23, 0)

    f1_excursions = excursions(readings, "F1", limit)
    f2_excursions = excursions(readings, "F2", limit)
    result = too_warm_report(f1_excursions + f2_excursions, day, now)

    assert result == [
        TooWarmTotal("F1", timedelta(hours=2)),
        TooWarmTotal("F2", timedelta(hours=2)),
    ]


def test_pipeline_from_readings_to_ranked_too_warm_totals_for_three_freezers_ac1_ac2_ac3_ac4():
    limit = -50.0
    day = date(2026, 12, 1)
    now = datetime(2026, 12, 1, 20, 0)
    readings = [
        Reading("F1", -55.0, datetime(2026, 12, 1, 1, 0)),
        Reading("F1", -55.0, datetime(2026, 12, 1, 10, 0)),
        Reading("F2", -45.0, datetime(2026, 12, 1, 2, 0)),
        Reading("F2", -45.0, datetime(2026, 12, 1, 3, 59)),
        Reading("F2", -55.0, datetime(2026, 12, 1, 4, 0)),
        Reading("F3", -45.0, datetime(2026, 12, 1, 15, 0)),
    ]

    f1_excursions = excursions(readings, "F1", limit)
    f2_excursions = excursions(readings, "F2", limit)
    f3_excursions = excursions(readings, "F3", limit)
    result = too_warm_report(f1_excursions + f2_excursions + f3_excursions, day, now)

    assert [total.freezer for total in result] == ["F3", "F2"]
    assert result[0] == TooWarmTotal("F3", now - datetime(2026, 12, 1, 15, 0))
    assert result[1] == TooWarmTotal("F2", timedelta(hours=2))
