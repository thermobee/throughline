"""Evaluate the cross-jurisdiction checks and decide which nodes to surface.

Same evaluator shape for both, so a caseworker editing checks.yaml and a caseworker
editing a program's surface_when are learning one rule, not two.
"""

from __future__ import annotations

from dataclasses import dataclass

from .content import Check, Corpus, Node


@dataclass
class Hit:
    check: Check

    @property
    def severity_rank(self) -> int:
        return {"critical": 0, "high": 1, "info": 2}.get(self.check.severity, 3)


def clause_matches(clause: dict[str, list[str]], answers: dict[str, str]) -> bool:
    """All keys in a clause must match. An unanswered question never matches, so an
    empty questionnaire surfaces nothing rather than everything."""
    for question_id, accepted in clause.items():
        given = answers.get(question_id)
        if given is None or given not in accepted:
            return False
    return True


def run_checks(corpus: Corpus, answers: dict[str, str]) -> list[Hit]:
    hits = [Hit(check=c) for c in corpus.checks if clause_matches(c.when, answers)]
    return sorted(hits, key=lambda h: (h.severity_rank, h.check.id))


def surfaced_nodes(corpus: Corpus, answers: dict[str, str]) -> list[Node]:
    """Nodes whose surface_when matches, minus anything excluded by a program the
    person already has. Surfacing is not a determination of eligibility (build-doc.md
    s7): it means 'worth reading', nothing more."""
    out: list[Node] = []
    for node in corpus.nodes.values():
        if not any(clause_matches(clause, answers) for clause in node.surface_when):
            continue
        if _excluded(corpus, node, answers):
            continue
        out.append(node)
    return sorted(out, key=lambda n: (n.sequence_weight, n.id))


def _excluded(corpus: Corpus, node: Node, answers: dict[str, str]) -> bool:
    """Excluded when a programme that supersedes this one is already in hand. Reuses
    the same `satisfied_when` clauses, so there is one definition of "already has it"."""
    for blocker_id in node.excluded_by:
        blocker = corpus.nodes.get(blocker_id)
        if blocker and any(clause_matches(clause, answers) for clause in blocker.satisfied_when):
            return True
    return False
