"""A freezer's lowest, highest and average temperature for one day."""

from __future__ import annotations

import math
from datetime import date

from sample_store.readings import Reading


def summary(readings: list[Reading], freezers: list[str], day: date) -> list[str]:
    """One summary line per freezer in `freezers`, for `day`, in the order given."""

    lines = []
    for freezer in freezers:
        day_readings = _on_day(readings, freezer, day)
        values, left_out = _split(day_readings)
        lines.append(_line(freezer, day, values, left_out))
    return lines


def _on_day(readings: list[Reading], freezer: str, day: date) -> list[Reading]:
    """One freezer's readings whose `taken_at` falls on `day`, in input order."""

    return [r for r in readings if r.freezer == freezer and r.taken_at.date() == day]


def _split(readings: list[Reading]) -> tuple[list[float], int]:
    """The finite Celsius values among `readings`, and how many were left out for not being a number."""

    values = [r.celsius for r in readings if math.isfinite(r.celsius)]
    left_out = len(readings) - len(values)
    return values, left_out


def _line(freezer: str, day: date, values: list[float], left_out: int) -> str:
    """The one summary line for `freezer` on `day`, from its finite values and how many readings were left out."""

    rendered_day = day.isoformat()

    if values:
        low, high = min(values), max(values)
        avg = sum(values) / len(values)
        n = len(values)
        reading_word = "reading" if n == 1 else "readings"
        count_note = f"{n} {reading_word}"
        if left_out:
            count_note += f", {left_out} reading{'' if left_out == 1 else 's'} left out: not a number"
        return (
            f"{freezer} on {rendered_day}: lowest {low:.1f} °C, highest {high:.1f} °C, "
            f"average {avg:.1f} °C ({count_note})"
        )

    if left_out:
        return (
            f"{freezer} on {rendered_day}: no readings recorded "
            f"({left_out} reading{'' if left_out == 1 else 's'} left out: not a number)"
        )
    return f"{freezer} on {rendered_day}: no readings recorded"
