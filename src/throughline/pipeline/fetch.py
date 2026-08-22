"""Paths and adapters. The fetching itself is `freshness.fetch`."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

from freshness.fetch import FetchResult, due, fetch_all as _fetch_all, fetch_one, load_manifest, save_manifest
from freshness.fetch import CADENCE_DAYS

from ..content import REPO_ROOT

STATE_DIR = REPO_ROOT / "pipeline" / "state"
SNAPSHOT_DIR = STATE_DIR / "snapshots"
MANIFEST = STATE_DIR / "manifest.json"

__all__ = [
    "CADENCE_DAYS", "FetchResult", "MANIFEST", "SNAPSHOT_DIR", "STATE_DIR",
    "due", "fetch_all", "fetch_one", "load_manifest", "save_manifest",
]


def fetch_all(sources: dict, today: dt.date, only_due: bool = True) -> list[FetchResult]:
    return _fetch_all(
        sources.values(), today,
        manifest_path=MANIFEST, snapshot_dir=SNAPSHOT_DIR, only_due=only_due,
    )
