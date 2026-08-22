"""Publish dated figures without publishing stale ones.

A general mechanism, extracted from a public-information tool but tied to none of it.
Nothing in this package knows what any figure means or which domain it came from.

The problem it addresses: a document that quotes numbers taken from someone else's web
page is wrong the moment that page changes, and nothing tells the author. The two common
responses are to state figures without dating them, which shifts the risk onto the
reader, or to avoid figures entirely, which shifts the work onto them. This is a third
option: state the figure, record where it came from and when it was last confirmed, and
withhold it automatically once that record stops supporting it.

Five parts, each usable on its own:

    model      a claim carries its own provenance and can say whether it still holds
    extract    reduce HTML or PDF to text stable enough to diff
    fetch      snapshot watched sources on a per-source cadence
    verify     confirm the cited page actually states the value
    report     say what changed and what it breaks, and never publish

`verify.claims_against_snapshots` is the part that does not exist elsewhere. Schema
validation confirms a claim is well-formed. This confirms it is true of the page it
cites, which is a different question and the one that matters.
"""

from .model import Claim, Source, StalenessPolicy
from .verify import claims_against_snapshots, prose_figures_not_claimed

__all__ = [
    "Claim",
    "Source",
    "StalenessPolicy",
    "claims_against_snapshots",
    "prose_figures_not_claimed",
]
__version__ = "0.1.0"
