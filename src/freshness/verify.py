"""Confirm that a cited page actually states the value being claimed.

This is the part that does not exist in ordinary schema validation, and it is the part
worth having. Validation asks "is this claim well-formed?" — does it carry a source, a
date, a plausible shape. That question can be answered yes about a claim that is
completely false.

This asks the other question: does the page it cites contain this figure?

Two failures it catches that nothing else does:

1. **A figure that has moved on.** The claim is well-formed and recently dated, but the
   number was superseded and nobody noticed. Adjustment-date staleness only catches this
   if the adjustment date was right, and an adjustment date set from the calendar rather
   than read from the source is a guess.

2. **A figure attributed to a page that never carried it.** Common when a claim is
   written from a summary, a press release or a colleague's note, and cited to the
   programme's front page.

The distinction between "checked and failed" and "could not be checked" is deliberate
and load-bearing. An unchecked claim reported as silence is how a verification step ends
up verifying nothing while reporting success.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .extract import figures


@dataclass(frozen=True)
class Unsupported:
    """The page was read, and the figure is not in it."""

    claim_id: str
    source_id: str
    missing: tuple[str, ...]
    already_flagged: bool = False

    def __str__(self) -> str:
        marker = "  [already marked unconfirmed]" if self.already_flagged else ""
        return f"{self.claim_id}: {', '.join(self.missing)} not found on {self.source_id}{marker}"


@dataclass(frozen=True)
class Unverifiable:
    """The page was never read, so nothing is known either way."""

    claim_id: str
    source_id: str
    why: str = "no snapshot"

    def __str__(self) -> str:
        return f"{self.claim_id}: {self.why} of {self.source_id}"


def claims_against_snapshots(
    claims: Iterable, snapshot_dir: Path, *, snapshot_suffix: str = ".txt"
) -> tuple[list[Unsupported], list[Unverifiable]]:
    """Check every claim's figures against a snapshot of the page it cites.

    Claims need `.id`, `.value`, `.source`, and optionally `.support`. Snapshots are
    plain text named for the source id, as written by `fetch`.

    Claims whose value contains no figure — a rule, a date range, a form number — are
    skipped rather than reported: there is nothing numeric to look for.
    """
    unsupported: list[Unsupported] = []
    unverifiable: list[Unverifiable] = []

    for claim in claims:
        wanted = figures(claim.value)
        if not wanted:
            continue
        snapshot = Path(snapshot_dir) / f"{claim.source}{snapshot_suffix}"
        if not snapshot.exists():
            unverifiable.append(Unverifiable(claim_id=claim.id, source_id=claim.source))
            continue
        missing = wanted - figures(snapshot.read_text(encoding="utf-8"))
        if missing:
            unsupported.append(
                Unsupported(
                    claim_id=claim.id,
                    source_id=claim.source,
                    missing=tuple(sorted(missing)),
                    already_flagged=getattr(claim, "support", "confirmed") != "confirmed",
                )
            )
    return unsupported, unverifiable


def prose_figures_not_claimed(body: str, claim_values: Iterable[str]) -> set[str]:
    """Figures written into prose that are not backed by any claim.

    Without this rule the whole scheme leaks. A page can carry a scrupulous table of
    dated, sourced figures and then restate one of them in a sentence, where it is
    invisible to the freshness machinery and cannot be withheld when it ages. The result
    is a page whose table says "withheld" two inches below a paragraph stating the
    superseded number.

    Prose may repeat a figure. It may not be the only place one lives.
    """
    claimed: set[str] = set()
    for value in claim_values:
        claimed |= figures(value)
    return figures(body) - claimed
