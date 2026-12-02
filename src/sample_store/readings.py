"""A freezer's temperature readings."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Reading:
    freezer: str
    celsius: float
    taken_at: datetime


def of_freezer(readings: list[Reading], freezer: str) -> list[Reading]:
    """One freezer's readings, oldest first."""

    return sorted((r for r in readings if r.freezer == freezer), key=lambda r: r.taken_at)


def latest(readings: list[Reading], freezer: str) -> Reading | None:
    """The freezer's newest reading, or None if it has none."""

    own = of_freezer(readings, freezer)
    return own[-1] if own else None
