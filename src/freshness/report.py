"""Say what changed, say what it breaks, and publish nothing.

The output is a review queue for a person, not an update. Every design choice here
follows from that.

**Figure changes rank above prose changes.** A reworded paragraph on a government page
is usually nothing. A moved dollar amount is the thing readers act on.

**Every changed source names the claims that depend on it.** A diff on its own asks the
reviewer to remember which assertions rest on that page. Listing them turns a research
task into a decision.

**Unchecked is reported as loudly as failed.** Silence about a claim that was never
verified is indistinguishable from silence about one that passed, and that is how a
verification step comes to verify nothing while reporting success.
"""

from __future__ import annotations

import datetime as dt
import difflib
from pathlib import Path
from typing import Iterable

from .fetch import FetchResult
from .verify import Unsupported, Unverifiable


def write_diff(source_id: str, previous: str, current: str, review_dir: Path) -> Path | None:
    if previous == current:
        return None
    review_dir.mkdir(parents=True, exist_ok=True)
    diff = difflib.unified_diff(
        previous.splitlines(), current.splitlines(),
        fromfile=f"{source_id} (last reviewed)", tofile=f"{source_id} (now)",
        lineterm="", n=2,
    )
    path = review_dir / f"{source_id}.diff"
    path.write_text("\n".join(diff) + "\n", encoding="utf-8")
    return path


def render(
    results: list[FetchResult],
    today: dt.date,
    *,
    unsupported: Iterable[Unsupported] = (),
    unverifiable: Iterable[Unverifiable] = (),
    dependants: dict[str, list[str]] | None = None,
    title: str = "Freshness report",
    review_path: str = "review/<source>.diff",
) -> str:
    """`dependants` maps a source id to descriptions of what currently rests on it."""
    dependants = dependants or {}
    unsupported = list(unsupported)
    unverifiable = list(unverifiable)

    changed = [r for r in results if r.changed]
    failed = [r for r in results if not r.ok]
    blocked = [r for r in failed if r.manual]
    broken = [r for r in failed if not r.manual]
    figure_moves = [r for r in changed if r.figures_added or r.figures_removed]

    lines = [
        f"{title} — {today.isoformat()}",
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
                lines.append(f"    appeared:    {', '.join(result.figures_added[:12])}")
            if result.figures_removed:
                lines.append(f"    disappeared: {', '.join(result.figures_removed[:12])}")
            for line in dependants.get(result.source_id, []):
                lines.append(f"    we assert:   {line}")
            lines.append("")

    other = [r for r in changed if r not in figure_moves]
    if other:
        lines += ["TEXT CHANGED — no figures moved", "-" * 60]
        lines += [f"  {r.source_id}: {r.url}" for r in other] + [""]

    if unsupported:
        lines += ["CLAIMS NOT FOUND ON THE PAGE THEY CITE", "-" * 60]
        lines += [f"  {u}" for u in unsupported] + [""]

    if unverifiable:
        lines += ["COULD NOT CHECK — no snapshot for the cited page", "-" * 60]
        lines += [f"  {u}" for u in unverifiable] + [""]

    if broken:
        lines += ["FETCH FAILED — a dead source is a broken citation", "-" * 60]
        lines += [f"  {r.source_id}: {r.error} ({r.url})" for r in broken] + [""]

    if blocked:
        lines += ["NOT MACHINE-READABLE — re-verify these by hand", "-" * 60]
        lines += [f"  {r.source_id}: {r.url}" for r in blocked] + [""]

    if not (changed or failed or unsupported or unverifiable):
        lines.append("No change. No action.")

    lines += [
        "",
        "Next step for a human:",
        f"  1. Read {review_path}",
        "  2. Correct the affected claim and bump its verified date",
        "  3. Commit. The commit is the publish.",
    ]
    return "\n".join(lines)
