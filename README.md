# Rigel sample store

Made up for a SHERPA demo: Rigel Sample Storage is not a real business line, and this is not real medical software.
Nothing here may be used with patients' samples.

The library behind Rigel's freezer monitoring screens:

- `sample_store.readings`: a freezer's temperature readings, and the latest one.
- `sample_store.excursions`: the times a freezer was warmer than its limit, and for how long.
- `sample_store.alarms`: raising an alarm for an excursion, acknowledging it, and listing the ones nobody has acknowledged yet.
- `sample_store.daily`: each monitored freezer's lowest, highest and average temperature for a day, or that it had none.

## Develop

```bash
python -m pip install -e ".[dev]"
python -m pytest
python -m ruff check .
```
