"""Command line entry points.

    python -m throughline validate     content correctness, exits non-zero on error
    python -m throughline build        render the static site
    python -m throughline check        run the questionnaire from the terminal
    python -m throughline fresh        run the freshness pipeline
    python -m throughline urls         confirm every registry URL still resolves
"""

from __future__ import annotations

import argparse
import datetime as dt
import sys

from .checks import run_checks, surfaced_nodes
from .content import load_corpus
from .graph import build_sequence
from .site import build as build_site
from .validate import errors, validate


def _cmd_validate(args) -> int:
    corpus = load_corpus()
    findings = validate(corpus)
    for finding in findings:
        print(finding)
    hard = errors(findings)
    print(f"\n{len(hard)} errors, {len(findings) - len(hard)} warnings")
    if args.strict and findings:
        return 1
    return 1 if hard else 0


def _cmd_build(args) -> int:
    corpus = load_corpus()
    hard = errors(validate(corpus))
    if hard:
        # A build that cannot validate must not produce a site. Wrong content in this
        # domain costs people money.
        for finding in hard:
            print(finding, file=sys.stderr)
        print(f"\nrefusing to build: {len(hard)} content errors", file=sys.stderr)
        return 1
    output = build_site(corpus, include_unreviewed=args.include_unreviewed)
    held = [s.id for s in corpus.scripts.values() if not s.publishable]
    if held and not args.include_unreviewed:
        print(f"withheld pending clinical review: {', '.join(sorted(held))}")
    print(f"built {output}")
    return 0


def _cmd_check(args) -> int:
    corpus = load_corpus()
    answers = dict(pair.split("=", 1) for pair in args.answer)
    known = {q.id for q in corpus.questions}
    unknown = set(answers) - known
    if unknown:
        print(f"unknown questions: {', '.join(sorted(unknown))}", file=sys.stderr)
        return 1

    hits = run_checks(corpus, answers)
    if hits:
        print("CHECKS")
        for hit in hits:
            print(f"  [{hit.check.severity}] {hit.check.title}")
            print(f"      {hit.check.say}")
            if hit.check.then:
                print(f"      Then: {hit.check.then}")
    nodes = surfaced_nodes(corpus, answers)
    steps = build_sequence(corpus, [n.id for n in nodes], answers)
    print("\nSEQUENCE")
    for step in steps:
        marker = "!" if step.is_blocked else " "
        print(f" {marker}{step.position}. {step.node.name}")
        print(f"      {step.reason}")
    print("\nNot a determination of eligibility.")
    return 0


def _cmd_fresh(args) -> int:
    from .pipeline.fetch import SNAPSHOT_DIR, fetch_all
    from .pipeline.report import render_report, write_diff

    corpus = load_corpus()
    today = dt.date.today()

    previous = {
        path.stem: path.read_text(encoding="utf-8")
        for path in SNAPSHOT_DIR.glob("*.txt")
    } if SNAPSHOT_DIR.exists() else {}

    results = fetch_all(corpus.sources, today, only_due=not args.all)

    for result in results:
        if result.changed:
            current = (SNAPSHOT_DIR / f"{result.source_id}.txt").read_text(encoding="utf-8")
            write_diff(result.source_id, previous.get(result.source_id, ""), current)

    report = render_report(corpus, results, today)
    print(report)

    if args.out:
        args.out.write_text(report + "\n", encoding="utf-8")

    # Non-zero means a human owes this repository some attention. It never means the
    # site is broken, and it never changes content.
    return 1 if any(r.changed or not r.ok for r in results) else 0


def _cmd_urls(args) -> int:
    import urllib.error
    import urllib.request

    corpus = load_corpus()
    bad = 0
    for source in corpus.sources.values():
        request = urllib.request.Request(
            source.url, method="HEAD", headers={"User-Agent": "ThroughlineFreshnessBot/0.1"}
        )
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                print(f"{response.status} {source.id}")
        except urllib.error.HTTPError as exc:
            print(f"{exc.code} {source.id}  {source.url}")
            bad += 1
        except Exception as exc:
            print(f"ERR {source.id}  {exc}")
            bad += 1
    print(f"\n{bad} unreachable")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="throughline", description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_validate = subparsers.add_parser("validate", help="check the content layer")
    p_validate.add_argument("--strict", action="store_true", help="treat warnings as failures")
    p_validate.set_defaults(func=_cmd_validate)

    p_build = subparsers.add_parser("build", help="render the static site")
    p_build.add_argument(
        "--include-unreviewed",
        action="store_true",
        help="also render scripts awaiting clinical review (for reviewers, not for publishing)",
    )
    p_build.set_defaults(func=_cmd_build)

    p_check = subparsers.add_parser("check", help="run the questionnaire in the terminal")
    p_check.add_argument("-a", "--answer", action="append", default=[], metavar="q_id=value")
    p_check.set_defaults(func=_cmd_check)

    p_fresh = subparsers.add_parser("fresh", help="run the freshness pipeline")
    p_fresh.add_argument("--all", action="store_true", help="ignore cadence and check every source")
    p_fresh.add_argument("--out", type=__import__("pathlib").Path, help="also write the report here")
    p_fresh.set_defaults(func=_cmd_fresh)

    p_urls = subparsers.add_parser("urls", help="confirm every registry URL resolves")
    p_urls.set_defaults(func=_cmd_urls)

    args = parser.parse_args(argv)
    return args.func(args)
