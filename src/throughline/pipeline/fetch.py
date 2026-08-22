"""Fetch and snapshot watched sources.

Standard library only. This code runs unattended on a schedule in the homelab
(build-doc.md s10.5), and the fewer things that can rot in it, the better.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path

from ..content import REPO_ROOT, Source
from .extract import PdfExtractionUnavailable, figures, pdf_to_text, to_text

STATE_DIR = REPO_ROOT / "pipeline" / "state"
SNAPSHOT_DIR = STATE_DIR / "snapshots"
MANIFEST = STATE_DIR / "manifest.json"

USER_AGENT = "ThroughlineFreshnessBot/0.1 (+content freshness checks; contact via repository)"
TIMEOUT_SECONDS = 30

# How often each cadence is re-checked. build-doc.md s9.
CADENCE_DAYS = {
    "continuous": 1,
    "annual-jan-jul": 7,
    "annual-aug": 7,
    "ad-hoc": 14,
    "static": 90,
}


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


def due(source: Source, today: dt.date, manifest: dict) -> bool:
    """Cadence-driven, not uniform. build-doc.md s9 is explicit that a uniform crawl is
    the wrong shape for this domain."""
    last = manifest.get(source.id, {}).get("fetched")
    if not last:
        return True
    interval = CADENCE_DAYS.get(source.cadence, 14)
    return (today - dt.date.fromisoformat(last)).days >= interval


def load_manifest() -> dict:
    if MANIFEST.exists():
        return json.loads(MANIFEST.read_text(encoding="utf-8"))
    return {}


def save_manifest(manifest: dict) -> None:
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def fetch_one(source: Source, today: dt.date, manifest: dict) -> FetchResult:
    if source.fetch == "manual":
        # The publisher blocks automated clients. We identify ourselves honestly and
        # take no for an answer rather than presenting a browser user-agent to get
        # around it. These sources are re-verified by a person.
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
    except Exception as exc:  # network, DNS, TLS, timeout
        return FetchResult(source.id, source.url, False, None, None, False, [], [], str(exc))

    try:
        if source.format == "pdf":
            text = pdf_to_text(body)
        else:
            text = to_text(body.decode("utf-8", errors="replace"))
    except PdfExtractionUnavailable as exc:
        return FetchResult(source.id, source.url, False, status, None, False, [], [], str(exc))

    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()

    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    snapshot = SNAPSHOT_DIR / f"{source.id}.txt"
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
        # Reviewed is the human gate. The pipeline never sets it to the new hash;
        # a person does, by committing after checking the diff.
        "reviewed_sha256": known.get("reviewed_sha256"),
    }

    return FetchResult(
        source_id=source.id,
        url=source.url,
        ok=True,
        status=status,
        sha256=digest,
        changed=changed,
        figures_added=sorted(after - before),
        figures_removed=sorted(before - after),
    )


def fetch_all(sources: dict[str, Source], today: dt.date, only_due: bool = True) -> list[FetchResult]:
    manifest = load_manifest()
    results = []
    for source in sources.values():
        if only_due and not due(source, today, manifest):
            continue
        results.append(fetch_one(source, today, manifest))
    save_manifest(manifest)
    return results
