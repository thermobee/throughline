"""Turn fetch results into a review queue a human works through.

build-doc.md s10.3: never auto-publish. Nothing in this module writes to content/.
Its only output is a report and a non-zero exit code.
"""

from __future__ import annotations

import datetime as dt
import difflib
from pathlib import Path

from ..content import Corpus
from .extract import figures
from .fetch import STATE_DIR, SNAPSHOT_DIR, FetchResult

REVIEW_DIR = STATE_DIR / "review"


def claims_citing(corpus: Corpus, source_id: str) -> list[str]:
    """What this tool currently asserts on the strength of that page. A caseworker
    reviewing a diff needs to know what breaks if the page moved."""
    return [
        f"{node.id}/{claim.id}: {claim.label} = {claim.value} (verified {claim.verified})"
        for node, claim in corpus.claims()
        if claim.source == source_id
    ]


def write_diff(source_id: str, previous: str, current: str) -> Path | None:
    if previous == current:
        return None
    REVIEW_DIR.mkdir(parents=True, exist_ok=True)
    diff = difflib.unified_diff(
        previous.splitlines(), current.splitlines(),
        fromfile=f"{source_id} (last reviewed)", tofile=f"{source_id} (now)",
        lineterm="", n=2,
    )
    path = REVIEW_DIR / f"{source_id}.diff"
    path.write_text("\n".join(diff) + "\n", encoding="utf-8")
    return path


def check_claims_against_snapshots(
    corpus: Corpus, snapshot_dir: Path | None = None
) -> tuple[list[str], list[str]]:
    """Compare every claim's figures against the page it cites.

    This is the strongest accuracy check here: it caught the 2026 DTC under-18
    supplement being attributed to a release that does not mention it, and the CDB
    maximum still sitting at the superseded launch figure.

    Returns (unsupported, unverifiable). The second list matters as much as the first:
    a claim whose snapshot is missing has not been checked, and reporting silence for
    it would let a figure go unverified forever while the run looks clean.
    """
    snapshot_dir = snapshot_dir or SNAPSHOT_DIR
    unsupported: list[str] = []
    unverifiable: list[str] = []

    for node, claim in corpus.claims():
        wanted = figures(claim.value)
        if not wanted:
            continue  # a rule, not a figure
        snapshot = snapshot_dir / f"{claim.source}.txt"
        if not snapshot.exists():
            unverifiable.append(f"{node.id}/{claim.id}: no snapshot of {claim.source}")
            continue
        missing = wanted - figures(snapshot.read_text(encoding="utf-8"))
        if missing:
            marker = "" if claim.support == "confirmed" else "  [already marked unconfirmed]"
            unsupported.append(
                f"{node.id}/{claim.id}: {', '.join(sorted(missing))} not found on {claim.source}{marker}"
            )
    return unsupported, unverifiable


def render_report(corpus: Corpus, results: list[FetchResult], today: dt.date) -> str:
    changed = [r for r in results if r.changed]
    failed = [r for r in results if not r.ok]
    figure_moves = [r for r in changed if r.figures_added or r.figures_removed]

    lines = [
        f"Throughline freshness report — {today.isoformat()}",
        "=" * 60,
        f"checked: {len(results)}   changed: {len(changed)}   failed: {len(failed)}",
        "",
        "Nothing below has been published. Content changes only by a human commit.",
        "",
    ]

    if figure_moves:
        lines += ["FIGURES MOVED — review first", "-" * 60]
        for result in figure_moves:
            lines.append(f"  {result.source_id}")
            if result.figures_added:
                lines.append(f"    appeared:   {', '.join(result.figures_added[:12])}")
            if result.figures_removed:
                lines.append(f"    disappeared:{', '.join(result.figures_removed[:12])}")
            for claim in claims_citing(corpus, result.source_id):
                lines.append(f"    we assert:  {claim}")
            lines.append("")

    other = [r for r in changed if r not in figure_moves]
    if other:
        lines += ["TEXT CHANGED — no figures moved", "-" * 60]
        lines += [f"  {r.source_id}: {r.url}" for r in other] + [""]

    blocked = [r for r in failed if r.manual]
    broken = [r for r in failed if not r.manual]

    unsupported, unverifiable = check_claims_against_snapshots(corpus)
    if unsupported:
        lines += ["CLAIMS NOT FOUND ON THE PAGE THEY CITE", "-" * 60]
        lines += [f"  {line}" for line in unsupported] + [""]

    if unverifiable:
        lines += ["COULD NOT CHECK — no snapshot for the cited page", "-" * 60]
        lines += [f"  {line}" for line in unverifiable] + [""]

    if broken:
        lines += ["FETCH FAILED — a dead source is a broken citation", "-" * 60]
        lines += [f"  {r.source_id}: {r.error} ({r.url})" for r in broken] + [""]

    if blocked:
        lines += ["NOT MACHINE-READABLE — re-verify these by hand", "-" * 60]
        lines += [f"  {r.source_id}: {r.url}" for r in blocked] + [""]

    if not changed and not failed and not unsupported and not unverifiable:
        lines.append("No change. No action.")

    lines += [
        "",
        "Next step for a human:",
        "  1. Read pipeline/state/review/<source>.diff",
        "  2. Correct the affected content file and bump its verified date",
        "  3. Commit. The commit is the publish.",
    ]
    return "\n".join(lines)
