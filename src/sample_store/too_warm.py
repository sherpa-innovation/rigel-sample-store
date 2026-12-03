"""How long each freezer spent too warm on a given day."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta

from sample_store.excursions import Excursion


@dataclass(frozen=True)
class TooWarmTotal:
    freezer: str
    total: timedelta


def too_warm_report(excursions: list[Excursion], day: date, now: datetime) -> list[TooWarmTotal]:
    """Each freezer's total too-warm time on `day`, longest first; freezers never too warm that day are omitted."""

    day_start = datetime.combine(day, time.min)
    day_end = day_start + timedelta(days=1)

    totals: dict[str, timedelta] = {}
    for excursion in excursions:
        end = excursion.ended_at or now
        overlap = min(end, day_end) - max(excursion.started_at, day_start)
        if overlap > timedelta(0):
            totals[excursion.freezer] = totals.get(excursion.freezer, timedelta()) + overlap

    result = [TooWarmTotal(freezer, total) for freezer, total in totals.items()]
    return sorted(result, key=lambda t: (-t.total, t.freezer))
