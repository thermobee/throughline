"""Static site build.

Read-only, citation-heavy, no client framework and no runtime (build-doc.md s10.4).
The only JavaScript is the questionnaire, which evaluates the same graph the Python
does, in the browser, so no answer ever leaves the machine.
"""

from __future__ import annotations

import datetime as dt
import json
import shutil
from dataclasses import asdict
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined
from markdown_it import MarkdownIt

from .content import Corpus, Node, load_corpus
from .graph import topological_order, unlocked_by

REPO_ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_DIR = REPO_ROOT / "templates"
STATIC_DIR = REPO_ROOT / "static"
OUTPUT_DIR = REPO_ROOT / "site"

_md = MarkdownIt("commonmark").enable("table")


def _environment() -> Environment:
    env = Environment(
        loader=FileSystemLoader(TEMPLATE_DIR),
        undefined=StrictUndefined,
        autoescape=True,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.filters["markdown"] = lambda text: _md.render(text or "")
    env.filters["isodate"] = lambda d: d.isoformat() if d else ""
    return env


def graph_payload(corpus: Corpus, today: dt.date) -> dict:
    """Everything the browser needs to build a plan without a server.

    build-doc.md s12 q1 asked whether the cross-check works without account linking.
    This is the answer: a self-report questionnaire over a static graph. No personal
    data is collected, transmitted, or stored.
    """
    return {
        "generated": today.isoformat(),
        "questions": [
            {
                "id": q.id,
                "text": q.text,
                "help": q.help,
                "default": q.default,
                "options": q.options,
            }
            for q in corpus.questions
        ],
        "checks": [
            {
                "id": c.id,
                "severity": c.severity,
                "title": c.title,
                "when": c.when,
                "say": c.say,
                "then": c.then,
                "links": c.links,
            }
            for c in corpus.checks
        ],
        "nodes": [
            {
                "id": n.id,
                "name": n.name,
                "short_name": n.short_name,
                "type": n.type,
                "jurisdiction": n.jurisdiction,
                "authority": n.authority,
                "gateway": n.gateway,
                "requires": n.requires,
                "sequence_after": n.sequence_after,
                "excluded_by": n.excluded_by,
                "sequence_weight": n.sequence_weight,
                "surface_when": n.surface_when,
                "satisfied_when": n.satisfied_when,
                "url": f"/programs/{n.id}/",
                "apply_route": n.apply.get("route", ""),
                "third_party_who": n.third_party.get("who", ""),
                "timeline": n.timeline.get("note", ""),
                "unlocks": [u.id for u in unlocked_by(corpus, n.id)],
            }
            for n in corpus.nodes.values()
        ],
    }


def _write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def build(
    corpus: Corpus | None = None,
    output: Path | None = None,
    today: dt.date | None = None,
    include_unreviewed: bool = False,
) -> Path:
    corpus = corpus or load_corpus()
    output = output or OUTPUT_DIR
    today = today or dt.date.today()
    env = _environment()

    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)

    ordered = topological_order(corpus)
    common = {
        "today": today,
        "corpus": corpus,
        "sources": corpus.sources,
        "build_date": today.isoformat(),
    }

    _write(output / "index.html", env.get_template("index.html").render(**common, questions=corpus.questions))
    _write(
        output / "sequence" / "index.html",
        env.get_template("sequence.html").render(
            **common,
            steps=[(i, n, unlocked_by(corpus, n.id)) for i, n in enumerate(ordered, start=1)],
        ),
    )
    _write(
        output / "checks" / "index.html",
        env.get_template("checks.html").render(**common, checks=corpus.checks),
    )
    _write(
        output / "sources" / "index.html",
        env.get_template("sources.html").render(
            **common,
            registry=sorted(corpus.sources.values(), key=lambda s: (s.tier, s.id)),
            claims=sorted(corpus.claims(), key=lambda pair: pair[1].verified),
        ),
    )
    _write(output / "about" / "index.html", env.get_template("about.html").render(**common))

    program_tpl = env.get_template("program.html")
    for node in corpus.nodes.values():
        _write(
            output / "programs" / node.id / "index.html",
            program_tpl.render(
                **common,
                node=node,
                unlocks=unlocked_by(corpus, node.id),
                blockers=[corpus.nodes[r] for r in node.requires if r in corpus.nodes],
                scripts=corpus.scripts_for(node.id, include_unreviewed),
                node_sources=[corpus.sources[s] for s in node.sources if s in corpus.sources],
            ),
        )

    script_tpl = env.get_template("script.html")
    for script in corpus.scripts.values():
        if not (include_unreviewed or script.publishable):
            continue
        _write(
            output / "scripts" / script.id / "index.html",
            script_tpl.render(
                **common,
                script=script,
                program=corpus.nodes.get(script.for_program),
                script_sources=[corpus.sources[s] for s in script.sources if s in corpus.sources],
            ),
        )

    _write(output / "graph.json", json.dumps(graph_payload(corpus, today), indent=2))

    for asset in STATIC_DIR.glob("*"):
        if asset.is_file():
            shutil.copy2(asset, output / asset.name)

    return output
