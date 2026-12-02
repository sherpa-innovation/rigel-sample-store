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

    if not person.strip():
        raise ValueError("an acknowledgement needs a person")
    if alarm.acknowledged_by is not None:
        raise ValueError(f"already acknowledged by {alarm.acknowledged_by}")
    return replace(alarm, acknowledged_by=person, acknowledged_at=now)
