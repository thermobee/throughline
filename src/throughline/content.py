"""Load and parse the content layer.

One file per program (build-doc.md s10.2). Frontmatter carries structure, the body
carries prose. Nothing in this module knows any fact about any program.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTENT_DIR = REPO_ROOT / "content"

FRONTMATTER_DELIM = "---"


class ContentError(Exception):
    """Raised when the content layer is malformed. Always fatal: a build that cannot
    parse its content must not produce a site."""


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    url: str
    publisher: str
    tier: int
    format: str
    cadence: str
    retrieved: dt.date
    http_verified: dt.date | None = None
    note: str | None = None
    watch_for: str | None = None
    permalink_exempt: bool = False
    # "auto" or "manual". Manual means the publisher blocks automated clients.
    fetch: str = "auto"


@dataclass(frozen=True)
class Claim:
    """A quantitative or rule-shaped assertion. Every one carries a source and a date,
    because build-doc.md s7 forbids stating a figure without both."""

    id: str
    label: str
    value: str
    kind: str
    effective: dt.date
    volatile: str
    source: str
    verified: dt.date
    note: str | None = None
    force_display: bool = False
    next_adjustment: dt.date | None = None
    # "confirmed" means a human or the pipeline has seen this value on the cited page.
    # Anything else is withheld from the site, however recently it was checked.
    support: str = "confirmed"

    # Fallback for figures with no known adjustment date. Two indexation cycles plus
    # slack (build-doc.md s9).
    STALE_AFTER_DAYS = 400

    def age_days(self, today: dt.date) -> int:
        return (today - self.verified).days

    def is_stale(self, today: dt.date) -> bool:
        """Staleness is a question about the adjustment calendar, not about age.

        Indexed figures do not decay gradually; they change on known dates. ODSP rates
        move every July 1, DTC amounts every January, the TDP program year every
        August 1. A figure is stale the day after its adjustment date passes without
        re-verification, however recently it was last checked.

        Age-based decay is the fallback for `volatile: ad-hoc`, where no adjustment
        date exists to key on.
        """
        if self.volatile == "annual" and self.next_adjustment:
            return today > self.next_adjustment
        return self.age_days(today) > self.STALE_AFTER_DAYS

    def stale_reason(self, today: dt.date) -> str | None:
        if not self.is_stale(today):
            return None
        if self.volatile == "annual" and self.next_adjustment:
            return f"adjustment date {self.next_adjustment} passed without re-verification"
        return f"unverified for {self.age_days(today)} days"

    def display_value(self, today: dt.date) -> str:
        """build-doc.md s9: a stale figure is worse than no figure.

        The number stays in content with its provenance intact. It stops being
        asserted to the reader as current.
        """
        if self.support != "confirmed":
            return "Withheld: the cited source has not been confirmed to carry this figure"
        if self.is_stale(today) and not self.force_display:
            return "Withheld: not verified recently enough to quote"
        return self.value


@dataclass
class Node:
    """A program, an action, or a step. All three sit in the same graph because the
    user experiences them as one sequence."""

    id: str
    name: str
    short_name: str
    type: str
    jurisdiction: str
    authority: str
    last_verified: dt.date
    status: str
    body: str
    path: Path
    delivers: list[str] = field(default_factory=list)
    gateway: bool = False
    requires: list[str] = field(default_factory=list)
    sequence_after: list[str] = field(default_factory=list)
    enabled_by: list[str] = field(default_factory=list)
    excluded_by: list[str] = field(default_factory=list)
    sequence_weight: int = 50
    apply: dict[str, Any] = field(default_factory=dict)
    third_party: dict[str, Any] = field(default_factory=dict)
    timeline: dict[str, Any] = field(default_factory=dict)
    surface_when: list[dict[str, list[str]]] = field(default_factory=list)
    # What it looks like for this node to be already done. Data, not code: a second
    # life event brings its own prerequisite-satisfying programmes with it.
    satisfied_when: list[dict[str, list[str]]] = field(default_factory=list)
    claims: list[Claim] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)

    @property
    def slug(self) -> str:
        return self.id

    @property
    def all_prerequisites(self) -> list[str]:
        """Hard requirements plus soft ordering edges. Both constrain the sequence;
        only `requires` is a genuine blocker."""
        return list(dict.fromkeys(self.requires + self.sequence_after))


@dataclass
class Script:
    """A third-party script: what to say to the doctor, the assessor, the caseworker.
    build-doc.md s8 angle 5."""

    id: str
    name: str
    short_name: str
    for_program: str
    third_party: str
    last_verified: dt.date
    body: str
    sources: list[str] = field(default_factory=list)
    clinical_review: str = "pending"

    @property
    def publishable(self) -> bool:
        """build-doc.md s6 wants the third-party step scripted. It does not license
        publishing clinical coaching that no clinician has read."""
        return self.clinical_review == "approved"


@dataclass
class Check:
    """A cross-jurisdiction detection rule. build-doc.md s4."""

    id: str
    severity: str
    title: str
    when: dict[str, list[str]]
    say: str
    then: str
    links: list[str] = field(default_factory=list)


@dataclass
class Question:
    id: str
    text: str
    options: list[dict[str, str]]
    help: str | None = None
    default: str | None = None


@dataclass
class Corpus:
    nodes: dict[str, Node]
    sources: dict[str, Source]
    checks: list[Check]
    questions: list[Question]
    scripts: dict[str, Script]

    def by_jurisdiction(self, jurisdiction: str) -> list[Node]:
        return [n for n in self.nodes.values() if n.jurisdiction == jurisdiction]

    def scripts_for(self, node_id: str, include_unreviewed: bool = False) -> list[Script]:
        return [
            s for s in self.scripts.values()
            if s.for_program == node_id and (include_unreviewed or s.publishable)
        ]

    def claims(self) -> list[tuple[Node, Claim]]:
        return [(n, c) for n in self.nodes.values() for c in n.claims]


def _as_date(value: Any, where: str) -> dt.date:
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str):
        try:
            return dt.date.fromisoformat(value)
        except ValueError as exc:
            raise ContentError(f"{where}: bad date {value!r}") from exc
    raise ContentError(f"{where}: expected a date, got {value!r}")


def split_frontmatter(text: str, path: Path) -> tuple[dict[str, Any], str]:
    if not text.startswith(FRONTMATTER_DELIM):
        raise ContentError(f"{path}: no frontmatter block")
    parts = text.split(FRONTMATTER_DELIM, 2)
    if len(parts) < 3:
        raise ContentError(f"{path}: unterminated frontmatter block")
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as exc:
        raise ContentError(f"{path}: invalid YAML frontmatter: {exc}") from exc
    if not isinstance(meta, dict):
        raise ContentError(f"{path}: frontmatter must be a mapping")
    return meta, parts[2].strip()


def _normalise_surface(raw: Any, path: Path) -> list[dict[str, list[str]]]:
    """surface_when is a list of clauses. Keys within a clause are ANDed, clauses are
    ORed. Values are always lists so the evaluator has one shape to handle."""
    if not raw:
        return []
    if not isinstance(raw, list):
        raise ContentError(f"{path}: surface_when must be a list of clauses")
    clauses = []
    for clause in raw:
        if not isinstance(clause, dict):
            raise ContentError(f"{path}: surface_when clause must be a mapping")
        clauses.append(
            {k: (v if isinstance(v, list) else [v]) for k, v in clause.items()}
        )
    return clauses


def load_node(path: Path) -> Node:
    meta, body = split_frontmatter(path.read_text(encoding="utf-8"), path)
    required = ("id", "name", "type", "jurisdiction", "authority", "last_verified", "status")
    missing = [k for k in required if k not in meta]
    if missing:
        raise ContentError(f"{path}: missing frontmatter keys: {', '.join(missing)}")

    claims = []
    for raw in meta.get("claims") or []:
        for key in ("id", "label", "value", "kind", "effective", "source", "verified"):
            if key not in raw:
                raise ContentError(f"{path}: claim missing {key!r}: {raw}")
        claims.append(
            Claim(
                id=raw["id"],
                label=raw["label"],
                value=str(raw["value"]),
                kind=raw["kind"],
                effective=_as_date(raw["effective"], f"{path} claim {raw['id']}"),
                volatile=raw.get("volatile", "ad-hoc"),
                source=raw["source"],
                verified=_as_date(raw["verified"], f"{path} claim {raw['id']}"),
                note=raw.get("note"),
                force_display=bool(raw.get("force_display", False)),
                support=raw.get("support", "confirmed"),
                next_adjustment=(
                    _as_date(raw["next_adjustment"], f"{path} claim {raw['id']}")
                    if raw.get("next_adjustment")
                    else None
                ),
            )
        )

    return Node(
        id=meta["id"],
        name=meta["name"],
        short_name=meta.get("short_name", meta["name"]),
        type=meta["type"],
        jurisdiction=meta["jurisdiction"],
        authority=meta["authority"],
        last_verified=_as_date(meta["last_verified"], str(path)),
        status=meta["status"],
        body=body,
        path=path,
        delivers=meta.get("delivers") or [],
        gateway=bool(meta.get("gateway", False)),
        requires=meta.get("requires") or [],
        sequence_after=meta.get("sequence_after") or [],
        enabled_by=meta.get("enabled_by") or [],
        excluded_by=meta.get("excluded_by") or [],
        sequence_weight=int(meta.get("sequence_weight", 50)),
        apply=meta.get("apply") or {},
        third_party=meta.get("third_party") or {},
        timeline=meta.get("timeline") or {},
        surface_when=_normalise_surface(meta.get("surface_when"), path),
        satisfied_when=_normalise_surface(meta.get("satisfied_when"), path),
        claims=claims,
        sources=meta.get("sources") or [],
    )


def load_script(path: Path) -> Script:
    meta, body = split_frontmatter(path.read_text(encoding="utf-8"), path)
    return Script(
        id=meta["id"],
        name=meta["name"],
        short_name=meta.get("short_name", meta["name"]),
        for_program=meta["for_program"],
        third_party=meta.get("third_party", ""),
        last_verified=_as_date(meta["last_verified"], str(path)),
        body=body,
        sources=meta.get("sources") or [],
        clinical_review=meta.get("clinical_review", "pending"),
    )


def load_sources(path: Path) -> dict[str, Source]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    out: dict[str, Source] = {}
    for entry in raw.get("sources") or []:
        source = Source(
            id=entry["id"],
            title=entry["title"],
            url=entry["url"],
            publisher=entry["publisher"],
            tier=int(entry["tier"]),
            format=entry.get("format", "html"),
            cadence=entry["cadence"],
            retrieved=_as_date(entry["retrieved"], f"source {entry['id']}"),
            http_verified=(
                _as_date(entry["http_verified"], f"source {entry['id']}")
                if entry.get("http_verified")
                else None
            ),
            note=entry.get("note"),
            watch_for=entry.get("watch_for"),
            permalink_exempt=bool(entry.get("permalink_exempt", False)),
            fetch=entry.get("fetch", "auto"),
        )
        if source.id in out:
            raise ContentError(f"duplicate source id: {source.id}")
        out[source.id] = source
    return out


def load_corpus(content_dir: Path | None = None) -> Corpus:
    content_dir = content_dir or CONTENT_DIR
    nodes: dict[str, Node] = {}
    for path in sorted((content_dir / "programs").glob("*.md")):
        node = load_node(path)
        if node.id in nodes:
            raise ContentError(f"duplicate node id {node.id!r} in {path}")
        nodes[node.id] = node

    scripts: dict[str, Script] = {}
    script_dir = content_dir / "scripts"
    if script_dir.is_dir():
        for path in sorted(script_dir.glob("*.md")):
            script = load_script(path)
            scripts[script.id] = script

    checks = [
        Check(
            id=c["id"],
            severity=c["severity"],
            title=c["title"],
            when={k: (v if isinstance(v, list) else [v]) for k, v in c["when"].items()},
            say=c["say"].strip(),
            then=c.get("then", "").strip(),
            links=c.get("links") or [],
        )
        for c in (yaml.safe_load((content_dir / "checks.yaml").read_text()) or {}).get("checks", [])
    ]

    questions = [
        Question(
            id=q["id"],
            text=q["text"],
            options=q["options"],
            help=q.get("help"),
            default=q.get("default"),
        )
        for q in (yaml.safe_load((content_dir / "questions.yaml").read_text()) or {}).get("questions", [])
    ]

    return Corpus(
        nodes=nodes,
        sources=load_sources(content_dir / "sources.yaml"),
        checks=checks,
        questions=questions,
        scripts=scripts,
    )
