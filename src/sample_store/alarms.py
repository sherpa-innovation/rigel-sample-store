"""Raising an alarm for an excursion, and acknowledging it."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from sample_store.excursions import Excursion

# A door opened for a moment is not an alarm.
ALARM_AFTER = timedelta(minutes=10)


@dataclass(frozen=True)
class Alarm:
    excursion: Excursion
    raised_at: datetime
    acknowledged_by: str | None = None
    acknowledged_at: datetime | None = None


def raise_alarm(excursion: Excursion, now: datetime) -> Alarm | None:
    """An alarm once the excursion has lasted `ALARM_AFTER`, else None."""

    return Alarm(excursion, now) if excursion.lasted(now) >= ALARM_AFTER else None


def acknowledge(alarm: Alarm, person: str, now: datetime) -> Alarm:
    """The alarm, acknowledged by `person`. Refused if someone already has."""

    stripped = person.strip()
    if not stripped:
        raise ValueError("an acknowledgement needs a person")
    if alarm.acknowledged_by is not None:
        raise ValueError(f"already acknowledged by {alarm.acknowledged_by}")
    return replace(alarm, acknowledged_by=stripped, acknowledged_at=now)


def unacknowledged(alarms: list[Alarm], freezer: str | None = None) -> list[Alarm]:
    """Alarms nobody has acknowledged yet, oldest raised first, optionally for one freezer."""

    if freezer is not None and not freezer.strip():
        raise ValueError("a freezer is needed")
    scoped = alarms if freezer is None else [a for a in alarms if a.excursion.freezer == freezer]
    pending = [a for a in scoped if a.acknowledged_by is None]
    return sorted(pending, key=lambda a: (a.raised_at, a.excursion.freezer))
