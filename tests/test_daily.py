from datetime import date, datetime

from sample_store.daily import summary

from sample_store.readings import Reading


def test_several_finite_readings_report_the_true_lowest_highest_and_mean_ac1():
    """Checks AC-1 and EC-4."""
    day = date(2026, 12, 1)
    readings = [
        Reading("F1", -80.0, datetime(2026, 12, 1, 1, 0)),
        Reading("F1", -70.0, datetime(2026, 12, 1, 2, 0)),
        Reading("F1", -75.0, datetime(2026, 12, 1, 3, 0)),
    ]

    result = summary(readings, ["F1"], day)

    assert result == ["F1 on 2026-12-01: lowest -80.0 °C, highest -70.0 °C, average -75.0 °C (3 readings)"]


def test_exactly_one_reading_gives_equal_lowest_highest_average_and_singular_count_ac2():
    """Checks AC-2 and EC-3."""
    day = date(2026, 12, 1)
    readings = [Reading("F1", -80.3, datetime(2026, 12, 1, 9, 0))]

    result = summary(readings, ["F1"], day)

    assert result == ["F1 on 2026-12-01: lowest -80.3 °C, highest -80.3 °C, average -80.3 °C (1 reading)"]


def test_no_readings_that_day_states_no_readings_recorded_with_no_numeric_value_ac3():
    """Checks AC-3 and EC-2."""
    day = date(2026, 12, 1)

    result = summary([], ["F1"], day)

    assert result == ["F1 on 2026-12-01: no readings recorded"]
    assert "0.0" not in result[0]


def test_readings_recorded_only_on_another_day_give_no_readings_recorded_for_this_day_ac3_ec2():
    """Checks AC-3 and EC-2."""
    day = date(2026, 12, 1)
    readings = [
        Reading("F1", -80.0, datetime(2026, 11, 30, 9, 0)),
        Reading("F1", -70.0, datetime(2026, 12, 2, 9, 0)),
    ]

    result = summary(readings, ["F1"], day)

    assert result == ["F1 on 2026-12-01: no readings recorded"]


def test_each_listed_freezer_gets_exactly_one_line_in_order_mixing_readings_and_none_ac4():
    """Checks AC-4."""
    day = date(2026, 12, 1)
    readings = [
        Reading("F1", -80.0, datetime(2026, 12, 1, 9, 0)),
        Reading("F3", -70.0, datetime(2026, 12, 1, 9, 0)),
    ]

    result = summary(readings, ["F1", "F2", "F3"], day)

    assert result == [
        "F1 on 2026-12-01: lowest -80.0 °C, highest -80.0 °C, average -80.0 °C (1 reading)",
        "F2 on 2026-12-01: no readings recorded",
        "F3 on 2026-12-01: lowest -70.0 °C, highest -70.0 °C, average -70.0 °C (1 reading)",
    ]


def test_an_empty_freezers_list_returns_an_empty_list_ac4_ec1():
    """Checks AC-4 and EC-1."""
    day = date(2026, 12, 1)
    readings = [Reading("F1", -80.0, datetime(2026, 12, 1, 9, 0))]

    assert summary(readings, [], day) == []


def test_average_is_the_mean_of_all_readings_not_of_lowest_and_highest_only_ac5():
    """Checks AC-5."""
    day = date(2026, 12, 1)
    readings = [
        Reading("F1", -80.0, datetime(2026, 12, 1, 1, 0)),
        Reading("F1", -70.0, datetime(2026, 12, 1, 2, 0)),
        Reading("F1", -78.0, datetime(2026, 12, 1, 3, 0)),
    ]

    result = summary(readings, ["F1"], day)

    assert result == ["F1 on 2026-12-01: lowest -80.0 °C, highest -70.0 °C, average -76.0 °C (3 readings)"]


def test_summary_line_matches_the_exact_wording_and_rounding_shape_of_ac6():
    """Checks AC-6 and EC-9 (values already at one decimal place, -81.2 and -78.9, are shown unchanged)."""
    day = date(2026, 12, 4)
    readings = [
        Reading("F-1", -81.2, datetime(2026, 12, 4, 0, 5)),
        Reading("F-1", -78.9, datetime(2026, 12, 4, 1, 5)),
    ] + [Reading("F-1", -80.11, datetime(2026, 12, 4, 2, i)) for i in range(10)]

    result = summary(readings, ["F-1"], day)

    assert result == ["F-1 on 2026-12-04: lowest -81.2 °C, highest -78.9 °C, average -80.1 °C (12 readings)"]


def test_readings_outside_the_day_are_excluded_including_both_midnight_boundaries_ac7_ec5():
    """Checks AC-7 and EC-5."""
    day = date(2026, 12, 1)
    readings = [
        Reading("F1", -80.0, datetime(2026, 11, 30, 23, 59)),
        Reading("F1", -70.0, datetime(2026, 12, 1, 0, 0)),
        Reading("F1", -60.0, datetime(2026, 12, 1, 23, 59)),
        Reading("F1", -50.0, datetime(2026, 12, 2, 0, 0)),
    ]

    result = summary(readings, ["F1"], day)

    assert result == ["F1 on 2026-12-01: lowest -70.0 °C, highest -60.0 °C, average -65.0 °C (2 readings)"]


def test_day_equal_to_todays_date_covers_its_readings_so_far_with_no_now_argument_ac7():
    """Checks AC-7."""
    today = date(2026, 12, 5)
    readings = [Reading("F1", -80.0, datetime(2026, 12, 5, 23, 59))]

    result = summary(readings, ["F1"], today)

    assert result == ["F1 on 2026-12-05: lowest -80.0 °C, highest -80.0 °C, average -80.0 °C (1 reading)"]


def test_nan_and_infinite_readings_are_left_out_and_counted_mixed_with_finite_ones_ac8_ec7():
    """Checks AC-8 and EC-7."""
    day = date(2026, 12, 1)
    readings = [
        Reading("F1", float("nan"), datetime(2026, 12, 1, 1, 0)),
        Reading("F1", float("inf"), datetime(2026, 12, 1, 2, 0)),
        Reading("F1", -80.0, datetime(2026, 12, 1, 3, 0)),
    ]

    result = summary(readings, ["F1"], day)

    assert result == [
        "F1 on 2026-12-01: lowest -80.0 °C, highest -80.0 °C, average -80.0 °C "
        "(1 reading, 2 readings left out: not a number)"
    ]


def test_a_freezer_with_only_non_finite_readings_reads_as_no_readings_recorded_plus_the_note_ac3_ac8_ec6():
    """Checks AC-3, AC-8 and EC-6."""
    day = date(2026, 12, 1)
    readings = [Reading("F1", float("nan"), datetime(2026, 12, 1, 9, 0))]

    result = summary(readings, ["F1"], day)

    assert result == ["F1 on 2026-12-01: no readings recorded (1 reading left out: not a number)"]


def test_summary_is_importable_and_callable_and_returns_a_list_of_str_ac9():
    """Checks AC-9."""
    day = date(2026, 12, 1)

    result = summary([], ["F1"], day)

    assert isinstance(result, list)
    assert all(isinstance(line, str) for line in result)
    assert result == ["F1 on 2026-12-01: no readings recorded"]


def test_reading_and_left_out_counts_use_singular_at_one_and_plural_otherwise_ec8():
    """Checks EC-8."""
    day = date(2026, 12, 1)

    two_readings = [
        Reading("F1", -80.0, datetime(2026, 12, 1, 1, 0)),
        Reading("F1", -70.0, datetime(2026, 12, 1, 2, 0)),
    ]
    assert "(2 readings)" in summary(two_readings, ["F1"], day)[0]

    mixed = [
        Reading("F1", -80.0, datetime(2026, 12, 1, 1, 0)),
        Reading("F1", float("nan"), datetime(2026, 12, 1, 2, 0)),
        Reading("F1", float("inf"), datetime(2026, 12, 1, 3, 0)),
    ]
    assert "(1 reading, 2 readings left out: not a number)" in summary(mixed, ["F1"], day)[0]


def test_a_reading_for_a_freezer_absent_from_freezers_contributes_to_no_line_ec10():
    """Checks EC-10."""
    day = date(2026, 12, 1)
    readings = [
        Reading("F2", -999.0, datetime(2026, 12, 1, 9, 0)),
        Reading("F1", -80.0, datetime(2026, 12, 1, 9, 0)),
    ]

    result = summary(readings, ["F1"], day)

    assert result == ["F1 on 2026-12-01: lowest -80.0 °C, highest -80.0 °C, average -80.0 °C (1 reading)"]


def test_a_freezer_name_repeated_in_freezers_produces_two_independent_lines_ec11():
    """Checks EC-11."""
    day = date(2026, 12, 1)
    readings = [Reading("F1", -80.0, datetime(2026, 12, 1, 9, 0))]

    result = summary(readings, ["F1", "F1"], day)

    assert result == [
        "F1 on 2026-12-01: lowest -80.0 °C, highest -80.0 °C, average -80.0 °C (1 reading)",
        "F1 on 2026-12-01: lowest -80.0 °C, highest -80.0 °C, average -80.0 °C (1 reading)",
    ]
    assert len(result) == 2


def test_an_empty_readings_list_reports_no_readings_recorded_for_every_listed_freezer_ac3_ec12():
    """Checks AC-3 and EC-12."""
    day = date(2026, 12, 1)

    result = summary([], ["F1", "F2"], day)

    assert result == [
        "F1 on 2026-12-01: no readings recorded",
        "F2 on 2026-12-01: no readings recorded",
    ]


def test_summary_does_not_mutate_or_reorder_the_input_readings_or_freezers_lists_ec13():
    """Checks EC-13."""
    day = date(2026, 12, 1)
    t = datetime(2026, 12, 1, 9, 0)
    readings = [Reading("F2", -80.0, t), Reading("F1", -70.0, t)]
    freezers = ["F2", "F1"]
    before_readings = list(readings)
    before_freezers = list(freezers)

    summary(readings, freezers, day)

    assert readings == before_readings
    assert freezers == before_freezers
