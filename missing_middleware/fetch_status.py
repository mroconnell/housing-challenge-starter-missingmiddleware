"""Fetch status file (docs/shared/FETCH_FALLBACK_PLAN.md, "In the model"): one row per reform, place, source and
consumer, saying whether the last run used the live fetch, a saved copy (with its date) or left the place out (with the
reason). Rows are dated (UTC) so the tool can show a dated flag.

    reference/fetch_status.csv   (path overridable with the environment variable MM_FETCH_STATUS, e.g. in tests)

Only the Charlotte TOD fallback writes here so far; the shared wiring for other cities is step 2 of that plan.
"""
from __future__ import annotations

import datetime as _dt
import os
from pathlib import Path

import pandas as pd

from missing_middleware.paths import REFERENCE

COLUMNS = ["reform", "place", "source", "used_by", "status", "copy_date", "event_date_utc", "reason"]
STATUSES = ("live", "saved copy", "left out")


def path() -> Path:
    return Path(os.environ.get("MM_FETCH_STATUS", REFERENCE / "fetch_status.csv"))


def record(reform: str, place: str, source: str, used_by: str, status: str, reason: str = "",
           copy_date: str = "", when: _dt.datetime | None = None) -> pd.DataFrame:
    """Write (replace) the row for (reform, place, source, used_by). Returns the whole table."""
    if status not in STATUSES:
        raise ValueError(f"status must be one of {STATUSES}")
    when = when or _dt.datetime.now(_dt.timezone.utc)
    f = path()
    T = pd.read_csv(f, dtype=str, keep_default_na=False) if f.exists() else pd.DataFrame(columns=COLUMNS)
    key = (T.reform == reform) & (T.place == place) & (T.source == source) & (T.used_by == used_by)
    row = {"reform": reform, "place": place, "source": source, "used_by": used_by, "status": status,
           "copy_date": copy_date, "event_date_utc": when.strftime("%Y-%m-%d"), "reason": reason}
    T = pd.concat([T[~key], pd.DataFrame([row])], ignore_index=True)[COLUMNS]
    T = T.sort_values(["reform", "place", "source", "used_by"], kind="stable").reset_index(drop=True)
    f.parent.mkdir(parents=True, exist_ok=True)
    T.to_csv(f, index=False)
    return T


def read() -> pd.DataFrame:
    f = path()
    return pd.read_csv(f, dtype=str, keep_default_na=False) if f.exists() else pd.DataFrame(columns=COLUMNS)
