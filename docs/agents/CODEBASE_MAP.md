# Codebase map

No Knowledge Run has populated this map yet; this file holds only the `## Connections` section, kept
up to date by each change that touches what this repository provides to, or uses from, another
repository of the Organization.

## Connections

### Provides

- `?` (library): `sample_store.alarms` — raising a freezer alarm for an excursion, acknowledging it,
  and listing the alarms nobody has acknowledged yet (oldest raised first, optionally scoped to one
  freezer), for the (out-of-repository) freezer-monitoring screens that hold a collection of alarms;
  `acknowledge()` stores `acknowledged_by` trimmed of leading/trailing spaces (and refuses a
  name that is only spaces), so a caller can look up alarms by an exact-match person name without
  re-trimming it first; paths: `src/sample_store/alarms.py` [cite: src/sample_store/alarms.py]
- `?` (library): `sample_store.daily` — each monitored freezer's lowest, highest and average temperature
  for a day, or that it had none, for the (out-of-repository) freezer-monitoring screens; `summary()` takes
  the day's readings, the list of freezers to report (so a freezer that never produced a reading still gets
  a line), and the day, and returns one formatted line per freezer, in the order given; paths:
  `src/sample_store/daily.py` [cite: src/sample_store/daily.py]

### Uses

(none found: `src/sample_store/alarms.py` only imports `Excursion` from `src/sample_store/excursions.py`,
inside this same repository) [cite: src/sample_store/alarms.py]
