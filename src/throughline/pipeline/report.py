"""Report adapter: maps this project's Corpus onto freshness's reporting."""

from __future__ import annotations

import datetime as dt
from pathlib import Path

from freshness.report import render, write_diff as _write_diff
from freshness.verify import claims_against_snapshots

from ..content import Corpus
from .fetch import STATE_DIR, SNAPSHOT_DIR, FetchResult

REVIEW_DIR = STATE_DIR / "review"


def write_diff(source_id: str, previous: str, current: str) -> Path | None:
    return _write_diff(source_id, previous, current, REVIEW_DIR)


def claims_citing(corpus: Corpus, source_id: str) -> list[str]:
    """What this tool asserts on the strength of a page, for the reviewer reading its diff."""
    return [
        f"{node.id}/{claim.id}: {claim.label} = {claim.value} (verified {claim.verified})"
        for node, claim in corpus.claims()
        if claim.source == source_id
    ]


def _flat_claims(corpus: Corpus):
    """Corpus claims, with node-qualified ids so a report line identifies the file."""
    from dataclasses import replace

    return [replace(claim, id=f"{node.id}/{claim.id}") for node, claim in corpus.claims()]


def check_claims_against_snapshots(corpus: Corpus, snapshot_dir: Path | None = None):
    unsupported, unverifiable = claims_against_snapshots(
        _flat_claims(corpus), snapshot_dir or SNAPSHOT_DIR
    )
    return [str(u) for u in unsupported], [str(u) for u in unverifiable]


def render_report(corpus: Corpus, results: list[FetchResult], today: dt.date) -> str:
    unsupported, unverifiable = check_claims_against_snapshots(corpus)
    return render(
        results, today,
        unsupported=unsupported, unverifiable=unverifiable,
        dependants={s: claims_citing(corpus, s) for s in corpus.sources},
        title="Throughline freshness report",
        review_path="pipeline/state/review/<source>.diff",
    )
