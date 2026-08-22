"""What a claim has to carry to be publishable, and when it stops being so."""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Protocol, runtime_checkable

WITHHELD_STALE = "Withheld: not verified recently enough to quote"
WITHHELD_UNSUPPORTED = "Withheld: the cited source has not been confirmed to carry this figure"


@dataclass(frozen=True)
class StalenessPolicy:
    """When a figure stops being quotable.

    Two regimes, because figures fail in two different ways.

    Indexed figures do not decay gradually; they change on a known date. A rate
    adjusted every July is exactly as trustworthy on the last day of June as the day it
    was set, and worthless the day after the adjustment. Age is the wrong question to
    ask about it: `next_adjustment` is the right one.

    Everything else has no such calendar, so age is all there is. The default of 400
    days is roughly two annual cycles plus slack; pick your own.

    A caution learned the hard way: an adjustment date guessed from the calendar rather
    than read from the source is still a guess. It will look authoritative and be wrong.
    Pair this with `verify` rather than trusting it alone.
    """

    stale_after_days: int = 400
    dated_volatility: str = "annual"

    def is_stale(
        self,
        *,
        volatile: str,
        verified: dt.date,
        today: dt.date,
        next_adjustment: dt.date | None = None,
    ) -> bool:
        if volatile == self.dated_volatility and next_adjustment:
            return today > next_adjustment
        return (today - verified).days > self.stale_after_days

    def reason(
        self,
        *,
        volatile: str,
        verified: dt.date,
        today: dt.date,
        next_adjustment: dt.date | None = None,
    ) -> str | None:
        if not self.is_stale(
            volatile=volatile, verified=verified, today=today, next_adjustment=next_adjustment
        ):
            return None
        if volatile == self.dated_volatility and next_adjustment:
            return f"adjustment date {next_adjustment} passed without re-verification"
        return f"unverified for {(today - verified).days} days"


DEFAULT_POLICY = StalenessPolicy()


@runtime_checkable
class SourceLike(Protocol):
    """The minimum a watched source must expose. Anything satisfying this can be fetched
    and diffed, whatever else it carries."""

    id: str
    url: str
    format: str      # "html" | "pdf"
    cadence: str
    fetch: str       # "auto" | "manual"


@dataclass(frozen=True)
class Source:
    """A page worth watching. Carry whatever else you need in your own type; this is the
    part `fetch` reads."""

    id: str
    url: str
    format: str = "html"
    cadence: str = "ad-hoc"
    fetch: str = "auto"
    permalink_exempt: bool = False


@runtime_checkable
class ClaimLike(Protocol):
    id: str
    value: str
    volatile: str
    verified: dt.date
    source: str
    support: str


@dataclass(frozen=True)
class Claim:
    """A figure with its provenance attached.

    `support` is the field most easily left out and the one that matters most. A claim
    can be perfectly well-formed, freshly dated, and cite a real page that does not
    mention it anywhere. Until something has confirmed the page states the value,
    `support` is not "confirmed" and the value is not published.
    """

    id: str
    value: str
    source: str
    verified: dt.date
    volatile: str = "ad-hoc"
    next_adjustment: dt.date | None = None
    support: str = "confirmed"
    force_display: bool = False
    owner: str = ""
    labels: dict[str, str] = field(default_factory=dict)

    def is_stale(self, today: dt.date, policy: StalenessPolicy = DEFAULT_POLICY) -> bool:
        return policy.is_stale(
            volatile=self.volatile,
            verified=self.verified,
            today=today,
            next_adjustment=self.next_adjustment,
        )

    def stale_reason(self, today: dt.date, policy: StalenessPolicy = DEFAULT_POLICY) -> str | None:
        return policy.reason(
            volatile=self.volatile,
            verified=self.verified,
            today=today,
            next_adjustment=self.next_adjustment,
        )

    def display_value(self, today: dt.date, policy: StalenessPolicy = DEFAULT_POLICY) -> str:
        """What to put in front of a reader.

        Withholding beats asserting. A reader who sees "withheld, check the source" is
        inconvenienced; a reader who sees a confidently wrong number acts on it.
        """
        if self.support != "confirmed":
            return WITHHELD_UNSUPPORTED
        if self.is_stale(today, policy) and not self.force_display:
            return WITHHELD_STALE
        return self.value
