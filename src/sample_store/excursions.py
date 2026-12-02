"""The times a freezer was warmer than its limit."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from sample_store.readings import Reading, of_freezer


@dataclass(frozen=True)
class Excursion:
    freezer: str
    started_at: datetime
    ended_at: datetime | None  # None while the freezer is still too warm
    warmest: float

    def lasted(self, now: datetime) -> timedelta:
        return (self.ended_at or now) - self.started_at


def excursions(readings: list[Reading], freezer: str, limit: float) -> list[Excursion]:
    """Each stretch above `limit`, oldest first. It ends at the first reading back at the limit or below."""

    found: list[Excursion] = []
    warm: list[Reading] = []
    for reading in of_freezer(readings, freezer):
        if reading.celsius > limit:
            warm.append(reading)
        elif warm:
            found.append(Excursion(freezer, warm[0].taken_at, reading.taken_at, max(r.celsius for r in warm)))
            warm = []
    if warm:
        found.append(Excursion(freezer, warm[0].taken_at, None, max(r.celsius for r in warm)))
    return found
