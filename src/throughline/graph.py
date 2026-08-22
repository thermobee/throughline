"""Ordering. build-doc.md s6: the output is a sequence, not a list.

A topological sort over declared dependency edges. Deterministic and testable, which
is the whole reason the edges live in content frontmatter instead of being re-derived
per request.
"""

from __future__ import annotations

from dataclasses import dataclass

from .content import Corpus, Node


class CycleError(Exception):
    """A dependency cycle. Unorderable, therefore unshippable."""


@dataclass
class Step:
    node: Node
    position: int
    blocked_by: list[str]
    reason: str
    done: bool = False

    @property
    def is_blocked(self) -> bool:
        return bool(self.blocked_by)


def topological_order(corpus: Corpus, node_ids: list[str] | None = None) -> list[Node]:
    """Kahn's algorithm, with ties broken by sequence_weight then id.

    The tie-break is not cosmetic: two runs over the same content must produce the
    same page, or diffs stop meaning anything.
    """
    ids = set(node_ids) if node_ids is not None else set(corpus.nodes)
    ids &= set(corpus.nodes)

    incoming = {i: set() for i in ids}
    for i in ids:
        for dep in corpus.nodes[i].all_prerequisites:
            if dep in ids:
                incoming[i].add(dep)

    ordered: list[Node] = []
    ready = sorted(
        (i for i in ids if not incoming[i]),
        key=lambda i: (corpus.nodes[i].sequence_weight, i),
    )
    remaining = dict(incoming)

    while ready:
        current = ready.pop(0)
        ordered.append(corpus.nodes[current])
        del remaining[current]
        newly_ready = []
        for other, deps in remaining.items():
            if current in deps:
                deps.discard(current)
                if not deps:
                    newly_ready.append(other)
        ready = sorted(
            set(ready) | set(newly_ready),
            key=lambda i: (corpus.nodes[i].sequence_weight, i),
        )

    if remaining:
        raise CycleError(f"dependency cycle among: {', '.join(sorted(remaining))}")
    return ordered


def unlocked_by(corpus: Corpus, node_id: str) -> list[Node]:
    """Everything that names this node as a hard requirement. The gateway claim in
    build-doc.md s5.1 is derived here rather than hand-maintained in two places."""
    return sorted(
        (n for n in corpus.nodes.values() if node_id in n.requires),
        key=lambda n: (n.sequence_weight, n.id),
    )


def prerequisite_closure(corpus: Corpus, node_id: str) -> list[str]:
    """Every hard requirement upstream of a node, transitively."""
    seen: list[str] = []
    stack = list(corpus.nodes[node_id].requires)
    while stack:
        current = stack.pop()
        if current in seen or current not in corpus.nodes:
            continue
        seen.append(current)
        stack.extend(corpus.nodes[current].requires)
    return seen


def build_sequence(corpus: Corpus, node_ids: list[str], answers: dict[str, str]) -> list[Step]:
    """Turn a set of surfaced nodes into a numbered plan.

    Prerequisites are pulled in even when they were not surfaced by the questionnaire:
    telling someone to apply for the CDB without the DTC ahead of it is the exact
    failure build-doc.md s6 describes.
    """
    expanded = list(node_ids)
    for node_id in node_ids:
        for dep in prerequisite_closure(corpus, node_id):
            if dep not in expanded:
                expanded.append(dep)

    steps: list[Step] = []
    for position, node in enumerate(topological_order(corpus, expanded), start=1):
        blocked_by = [d for d in node.requires if not _satisfied(corpus, d, answers)]
        done = _satisfied(corpus, node.id, answers)
        steps.append(
            Step(
                node=node,
                position=position,
                blocked_by=blocked_by,
                reason=_reason(corpus, node, blocked_by, done),
                done=done,
            )
        )
    return steps


def _satisfied(corpus: Corpus, dep_id: str, answers: dict[str, str]) -> bool:
    """Is a prerequisite already done, according to what the person told us?

    Self-report only. There is no account linking and no verification, which is the
    deliberate answer to build-doc.md s12 q1.
    """
    if dep_id == "dtc":
        return answers.get("q_dtc_status") == "approved"
    if dep_id == "file-tax-return":
        return answers.get("q_filed_return") == "yes"
    if dep_id == "odsp":
        return answers.get("q_odsp_status") == "receiving"
    return False


def _reason(corpus: Corpus, node: Node, blocked_by: list[str], done: bool = False) -> str:
    if done:
        # Kept in the list rather than hidden: a caseworker needs to see that the
        # prerequisite was accounted for, not wonder whether the tool forgot it.
        return "Already done, according to the answers given."
    if blocked_by:
        names = ", ".join(corpus.nodes[b].short_name for b in blocked_by if b in corpus.nodes)
        return f"Cannot start yet. Requires {names} first."
    if node.gateway:
        opened = unlocked_by(corpus, node.id)
        if opened:
            return f"Gateway. Approval here opens {len(opened)} further programs."
    return "Ready to start now."
