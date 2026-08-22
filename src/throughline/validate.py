"""Content validation. The build fails rather than publishing something unsound.

Each rule below traces to a line in build-doc.md. Rules without a citation do not
belong here.
"""

from __future__ import annotations

import datetime as dt
import re
from dataclasses import dataclass
from urllib.parse import urlsplit

from .content import Corpus
from .graph import CycleError, topological_order
from .pipeline.extract import figures

# Days after which a claim is treated as stale. Indexed figures move in January and
# July (build-doc.md s9), so anything unverified for longer than roughly two
# adjustment cycles is suspect.
STALE_AFTER_DAYS = 400
WARN_AFTER_DAYS = 210


@dataclass(frozen=True)
class Finding:
    level: str  # error | warning
    rule: str
    where: str
    message: str

    def __str__(self) -> str:
        return f"[{self.level}] {self.rule}: {self.where}: {self.message}"


def validate(corpus: Corpus, today: dt.date | None = None) -> list[Finding]:
    today = today or dt.date.today()
    findings: list[Finding] = []
    findings += _sources_resolve(corpus)
    findings += _claims_are_sourced_and_dated(corpus, today)
    findings += _edges_resolve(corpus)
    findings += _graph_is_acyclic(corpus)
    findings += _surface_questions_exist(corpus)
    findings += _checks_are_answerable(corpus)
    findings += _third_party_named(corpus)
    findings += _no_orphan_sources(corpus)
    findings += _every_node_links_out(corpus)
    findings += _prose_figures_are_claims(corpus, today)
    findings += _sources_are_permalinks(corpus)
    return findings


def errors(findings: list[Finding]) -> list[Finding]:
    return [f for f in findings if f.level == "error"]


def _sources_resolve(corpus: Corpus) -> list[Finding]:
    """build-doc.md s7: always link out to the authoritative page."""
    out = []
    for node in corpus.nodes.values():
        for source_id in node.sources:
            if source_id not in corpus.sources:
                out.append(Finding("error", "source-resolves", node.id, f"unknown source {source_id!r}"))
    for script in corpus.scripts.values():
        for source_id in script.sources:
            if source_id not in corpus.sources:
                out.append(Finding("error", "source-resolves", script.id, f"unknown source {source_id!r}"))
    return out


def _claims_are_sourced_and_dated(corpus: Corpus, today: dt.date) -> list[Finding]:
    """build-doc.md s7: never state a dollar figure without a date and a source.
    build-doc.md s9: a stale figure here is worse than no figure."""
    out = []
    for node, claim in corpus.claims():
        where = f"{node.id}/{claim.id}"
        if claim.source not in corpus.sources:
            out.append(Finding("error", "claim-sourced", where, f"unknown source {claim.source!r}"))
        if claim.verified > today:
            out.append(Finding("error", "claim-dated", where, "verified date is in the future"))
        # build-doc.md s9 tuned to change cadence: an indexed figure with no known
        # adjustment date is one the freshness pipeline cannot do its job for.
        if claim.volatile == "annual" and not claim.next_adjustment:
            out.append(
                Finding("error", "claim-adjustment", where, "volatile: annual with no next_adjustment")
            )
        if claim.next_adjustment and claim.next_adjustment <= claim.verified:
            out.append(
                Finding(
                    "error", "claim-adjustment", where,
                    f"next_adjustment {claim.next_adjustment} is not after verified {claim.verified}",
                )
            )

        if claim.support != "confirmed":
            level = "error" if claim.force_display else "warning"
            out.append(
                Finding(level, "claim-support", where,
                        f"support: {claim.support}; the cited source is not confirmed to carry this value")
            )

        if claim.is_stale(today):
            # Not an error: the renderer withholds the value rather than asserting it.
            # It becomes an error only if the content insists on displaying it anyway.
            level = "error" if claim.force_display else "warning"
            out.append(
                Finding(level, "claim-fresh", where, f"{claim.stale_reason(today)}; value withheld from the site")
            )
        elif claim.age_days(today) > WARN_AFTER_DAYS and not claim.next_adjustment:
            out.append(Finding("warning", "claim-fresh", where, f"unverified for {claim.age_days(today)} days"))
        if claim.value.strip().startswith("$") and claim.kind not in {"amount", "deadline"}:
            out.append(Finding("warning", "claim-kind", where, "dollar value not marked as an amount"))
    return out


def _edges_resolve(corpus: Corpus) -> list[Finding]:
    out = []
    for node in corpus.nodes.values():
        for field_name in ("requires", "sequence_after", "enabled_by", "excluded_by"):
            for target in getattr(node, field_name):
                if target not in corpus.nodes:
                    out.append(
                        Finding("error", "edge-resolves", node.id, f"{field_name} -> unknown node {target!r}")
                    )
        if node.id in node.requires:
            out.append(Finding("error", "edge-resolves", node.id, "requires itself"))
    return out


def _graph_is_acyclic(corpus: Corpus) -> list[Finding]:
    """build-doc.md s6: the ordering is the product. An unorderable graph has none."""
    try:
        topological_order(corpus)
    except CycleError as exc:
        return [Finding("error", "graph-acyclic", "content/programs", str(exc))]
    return []


def _surface_questions_exist(corpus: Corpus) -> list[Finding]:
    known = {q.id: {o["value"] for o in q.options} for q in corpus.questions}
    out = []
    for node in corpus.nodes.values():
        for clause in list(node.surface_when) + list(node.satisfied_when):
            for question_id, values in clause.items():
                if question_id not in known:
                    out.append(
                        Finding("error", "surface-answerable", node.id, f"unknown question {question_id!r}")
                    )
                    continue
                for value in values:
                    if str(value) not in known[question_id]:
                        out.append(
                            Finding(
                                "error",
                                "surface-answerable",
                                node.id,
                                f"{question_id} has no option {value!r}",
                            )
                        )
    return out


def _checks_are_answerable(corpus: Corpus) -> list[Finding]:
    known = {q.id: {o["value"] for o in q.options} for q in corpus.questions}
    out = []
    for check in corpus.checks:
        for question_id, values in check.when.items():
            if question_id not in known:
                out.append(Finding("error", "check-answerable", check.id, f"unknown question {question_id!r}"))
                continue
            for value in values:
                if str(value) not in known[question_id]:
                    out.append(
                        Finding("error", "check-answerable", check.id, f"{question_id} has no option {value!r}")
                    )
        for link in check.links:
            if link not in corpus.nodes:
                out.append(Finding("error", "check-links", check.id, f"unknown node {link!r}"))
    return out


def _third_party_named(corpus: Corpus) -> list[Finding]:
    """build-doc.md s6: every abandonment point is a step requiring someone else, and
    the tool must name who, what they produce, and what to ask for."""
    out = []
    for node in corpus.nodes.values():
        if node.type == "step":
            continue
        for key in ("who", "produces", "ask_for"):
            if not node.third_party.get(key):
                out.append(Finding("warning", "third-party-named", node.id, f"third_party.{key} is empty"))
    return out


def _no_orphan_sources(corpus: Corpus) -> list[Finding]:
    """A source nothing cites is a page the pipeline fetches for no reason."""
    cited = {s for n in corpus.nodes.values() for s in n.sources}
    cited |= {c.source for _, c in corpus.claims()}
    cited |= {s for sc in corpus.scripts.values() for s in sc.sources}
    return [
        Finding("warning", "source-cited", source_id, "in the registry but cited nowhere")
        for source_id in corpus.sources
        if source_id not in cited
    ]


def _every_node_links_out(corpus: Corpus) -> list[Finding]:
    """build-doc.md s7: not the system of record, so always link out to the
    authoritative page. A program page with no official link is not publishable."""
    return [
        Finding("error", "links-out", node.id, "cites no official page")
        for node in corpus.nodes.values()
        if not node.sources
    ]


def _prose_figures_are_claims(corpus: Corpus, today: dt.date) -> list[Finding]:
    """A figure written into prose is invisible to the freshness pipeline and cannot be
    withheld when it goes stale, which is how a page ends up quoting a number its own
    claims table refuses to. build-doc.md s7 and s9.

    Prose may repeat a figure, but only one that exists as a dated, sourced claim on the
    same node, and only while that claim is still fresh.
    """
    out = []
    for node in corpus.nodes.values():
        claimed = {f for claim in node.claims for f in figures(claim.value)}
        stale = {
            f
            for claim in node.claims
            if claim.is_stale(today)
            for f in figures(claim.value)
        }
        for figure in sorted(figures(node.body)):
            if figure not in claimed:
                out.append(
                    Finding("error", "prose-figure", node.id, f"{figure} in prose is not a claim on this node")
                )
            elif figure in stale:
                out.append(
                    Finding(
                        "error",
                        "prose-figure",
                        node.id,
                        f"{figure} in prose restates a stale claim the site withholds",
                    )
                )
    return out


# Path shapes that mean "go hunting from here": news indexes, publication listings,
# search results, category browses, bare domain roots.
_LANDING_PATTERNS = [
    re.compile(r"^/?$"),
    re.compile(r"/(news|publications?|releases?|index|search|results|category|categories|browse|all|archive)(-eng|-fra)?(\.html?)?/?$", re.I),
    re.compile(r"[?&](s|q|query|search)=", re.I),
]


def _sources_are_permalinks(corpus: Corpus) -> list[Finding]:
    """A citation that requires the reader to go hunting is not a citation.

    Every source must resolve to the page carrying the fact, not to the index that
    page is listed on. Registry entries may set `permalink_exempt: true` with a note
    when a publisher genuinely offers no deep link.
    """
    out = []
    for source in corpus.sources.values():
        if source.permalink_exempt:
            continue
        parsed = urlsplit(source.url)
        target = parsed.path + (f"?{parsed.query}" if parsed.query else "")
        for pattern in _LANDING_PATTERNS:
            if pattern.search(target):
                out.append(
                    Finding("error", "source-permalink", source.id,
                            f"{source.url} looks like an index or listing page, not the page carrying the fact")
                )
                break
    return out
