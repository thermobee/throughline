"""Snapshot watched sources on a per-source cadence.

Standard library only, deliberately: this runs unattended on a schedule, and the fewer
things in it that can rot, the better.

Two design rules worth keeping if you adapt this.

**Cadence is per source, not global.** A regulation index that changes continuously and
a form page that changes once every few years do not deserve the same attention. A
uniform crawl either hammers the stable pages or misses the volatile ones.

**A publisher that blocks automated clients gets to.** Sources may declare
`fetch: "manual"`. They are reported as needing a human, not retried behind a browser
user-agent. Presenting a false user-agent to defeat an access control is not a technical
workaround, it is ignoring an answer you were given.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .extract import PdfExtractionUnavailable, figures, pdf_to_text, to_text

USER_AGENT = "FreshnessBot/0.1 (+automated content freshness checks)"
TIMEOUT_SECONDS = 30

# Days between re-checks, by declared cadence. Tune to your sources; the point is that
# these differ from each other, not that these particular numbers are right.
CADENCE_DAYS = {
    "continuous": 1,
    "annual-jan-jul": 7,
    "annual-aug": 7,
    "weekly": 7,
    "ad-hoc": 14,
    "static": 90,
}
DEFAULT_CADENCE_DAYS = 14


@dataclass
class FetchResult:
    source_id: str
    url: str
    ok: bool
    status: int | None
    sha256: str | None
    changed: bool
    figures_added: list[str]
    figures_removed: list[str]
    error: str | None = None
    manual: bool = False


def due(source, today: dt.date, manifest: dict) -> bool:
    last = manifest.get(source.id, {}).get("fetched")
    if not last:
        return True
    interval = CADENCE_DAYS.get(source.cadence, DEFAULT_CADENCE_DAYS)
    return (today - dt.date.fromisoformat(last)).days >= interval


def load_manifest(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save_manifest(path: Path, manifest: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def fetch_one(source, today: dt.date, manifest: dict, snapshot_dir: Path) -> FetchResult:
    if getattr(source, "fetch", "auto") == "manual":
        return FetchResult(
            source.id, source.url, False, None, None, False, [], [],
            "publisher blocks automated fetching; re-verify by hand", manual=True,
        )

    request = urllib.request.Request(source.url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            status = response.status
            body = response.read()
    except urllib.error.HTTPError as exc:
        return FetchResult(source.id, source.url, False, exc.code, None, False, [], [], f"HTTP {exc.code}")
    except Exception as exc:
        return FetchResult(source.id, source.url, False, None, None, False, [], [], str(exc))

    try:
        text = pdf_to_text(body) if source.format == "pdf" else to_text(body.decode("utf-8", errors="replace"))
    except PdfExtractionUnavailable as exc:
        return FetchResult(source.id, source.url, False, status, None, False, [], [], str(exc))

    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()

    snapshot_dir.mkdir(parents=True, exist_ok=True)
    snapshot = snapshot_dir / f"{source.id}.txt"
    previous_text = snapshot.read_text(encoding="utf-8") if snapshot.exists() else None

    known = manifest.get(source.id, {})
    changed = bool(known.get("sha256")) and known["sha256"] != digest
    before = figures(previous_text) if previous_text else set()
    after = figures(text)

    snapshot.write_text(text, encoding="utf-8")
    manifest[source.id] = {
        "url": source.url,
        "sha256": digest,
        "fetched": today.isoformat(),
        "status": status,
        "cadence": source.cadence,
        # Never advanced by this code. A person sets it by reviewing the diff and
        # committing, which is what makes "never auto-publish" structural rather than a
        # matter of anyone's discipline.
        "reviewed_sha256": known.get("reviewed_sha256"),
    }

    return FetchResult(
        source_id=source.id, url=source.url, ok=True, status=status, sha256=digest,
        changed=changed,
        figures_added=sorted(after - before),
        figures_removed=sorted(before - after),
    )


def fetch_all(
    sources: Iterable, today: dt.date, manifest_path: Path, snapshot_dir: Path,
    only_due: bool = True,
) -> list[FetchResult]:
    manifest = load_manifest(manifest_path)
    results = [
        fetch_one(source, today, manifest, snapshot_dir)
        for source in sources
        if not only_due or due(source, today, manifest)
    ]
    save_manifest(manifest_path, manifest)
    return results
