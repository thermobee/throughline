# Publishing dated figures without publishing stale ones

Documentation of a technique. Not a pitch, and not a proposal to anyone.

The code is in [`src/freshness/`](../src/freshness/). It has no dependencies outside the
standard library, no knowledge of the domain it was extracted from, and a test that fails
if either changes.

---

## The problem

Any document that quotes a number taken from someone else's web page is wrong the moment
that page changes, and nothing tells the author. Benefit rates, fee schedules, tax
thresholds, contribution limits, eligibility cut-offs: all indexed, all revised on
schedules the person quoting them does not control.

There are broadly two existing responses.

**State the amount and don't date it.** The reader gets a number with no way to tell
whether it is current, and the risk transfers to them. This is the common case, and it is
worse than it looks: a confidently-presented stale figure is acted on.

**Avoid amounts entirely.** Describe the programme, link to the official page, let the
reader find the number. Honest, and it dodges the liability, but it pushes the work back
onto the person least equipped to do it — which was the reason for writing the summary.

This is a third option: **state the figure, record where it came from and when it was last
confirmed, and withhold it automatically once that record stops supporting it.**

---

## The parts

### 1. A claim carries its own provenance

A figure is never a bare literal in a template. It is a record:

```yaml
- id: max-monthly
  value: "$204.20/month"
  effective: "2026-07-01"
  volatile: annual
  next_adjustment: "2027-07-01"
  source: amount-page
  verified: "2026-08-22"
  support: confirmed
```

Nothing renders a figure that lacks a source id and a verification date. Enforce it in
the validator, and enforce it in the codebase too: a test that greps the application code
for currency symbols and fails the build is cheap and catches the shortcut everyone
eventually takes.

### 2. Staleness keys on the adjustment calendar, not on age

Age-based decay — "flag anything unverified for more than N days" — is the obvious rule
and it is the wrong one for indexed figures. They do not decay gradually. They change on
a known date.

A rate adjusted every July is exactly as trustworthy on 30 June as the day it was set,
and worthless on 2 July. Age cannot express that. `next_adjustment` can:

> A claim is stale the day after its adjustment date passes without re-verification,
> however recently it was last checked.

Age-based decay stays as the fallback for figures with no known adjustment date.

**The catch, learned by getting it wrong.** An adjustment date set from the calendar
rather than read from the source is a guess, and it will look authoritative. In the
project this came from, a figure was given a `next_adjustment` a year out when the
adjustment it had *already missed* was two months in the past. The rule reported it
fresh. Part 4 is what caught it.

### 3. Withholding beats asserting

When a claim stops being supportable, the value is replaced at render time:

> Withheld: not verified recently enough to quote

The record keeps its provenance and its history. What stops is the assertion. A reader
who sees this is inconvenienced and follows the link; a reader who sees a stale number
acts on it. Only the second one is a real failure.

### 4. Verify the cited page actually says it

**This is the part that does not exist elsewhere, and it is the part worth having.**

Schema validation asks: is this claim well-formed? Does it carry a source, a date, a
plausible shape? That question can be answered *yes* about a claim that is entirely
false.

The other question is: does the page it cites contain this figure? Answer it by
extracting the figures from a snapshot of the cited page and comparing:

```
CLAIMS NOT FOUND ON THE PAGE THEY CITE
  cdb/max-monthly: $200 not found on amount-page
```

Two failures it catches that nothing else does:

- **A figure that moved on.** Well-formed, recently dated, superseded, and nobody
  noticed — including when the adjustment date was guessed wrong.
- **A figure attributed to a page that never carried it.** Common when a claim is written
  from a press release or a colleague's note and cited to the programme's front page.

On its first run against real content this found five defects, including a maximum
sitting at a superseded value that a well-maintained national tool had already updated.

**Report "could not check" as loudly as "failed."** A claim whose snapshot is missing has
not been verified, and reporting silence for it is indistinguishable from reporting a
pass. In this project, snapshots were gitignored, so in CI the check silently verified
nothing and reported success for one commit. Splitting the result into *unsupported* and
*unverifiable* fixes it.

### 5. Close the prose leak

Without one more rule the whole scheme leaks. A page can carry a scrupulous table of
dated, sourced figures and then restate one in a sentence — where it is invisible to all
of the above and cannot be withheld when it ages. The result is a table reading "withheld"
two inches below a paragraph stating the superseded number.

> Any figure appearing in prose must also exist as a dated, sourced claim on the same
> page, and must not be one the page is withholding.

Prose may repeat a figure. It may not be the only place one lives.

### 6. Fetch, diff, flag — and never publish

The loop: fetch each watched source on its own cadence, reduce it to text, diff against
the last snapshot, and write a review queue.

**Extract text before hashing.** Hashing raw HTML flags every page every day on CSP
nonces, cache-busters and request timestamps, and the queue becomes noise within a week.
Strip to visible text and mask the volatile tokens.

**Rank figure changes above prose changes,** and list what depends on the changed page:

```
FIGURES MOVED — review first
  amount-page
    appeared:    $204.20
    disappeared: $200
    we assert:   cdb/max-monthly: Maximum monthly amount = $200 (verified 2026-08-19)
```

A diff alone asks the reviewer to remember which assertions rest on that page. Naming
them turns a research task into a decision.

**Cadence is per source.** A regulation index that changes continuously and a form page
that changes every few years do not merit the same attention.

**Never auto-publish.** The pipeline may notice. It may not edit. The manifest tracks both
the current hash and the last human-reviewed hash, and *only a person advances the second
one*, by reviewing the diff and committing. That is what makes the guarantee structural
rather than a matter of anyone's discipline. Give the scheduled job no write access to the
content directory and no deploy credentials, and the property holds even when someone is
in a hurry.

### 7. Take no for an answer

Some publishers block automated clients. Sources can declare `fetch: manual`; they are
reported as needing a person rather than retried behind a browser user-agent.

Presenting a false user-agent to defeat an access control is not a technical workaround.
It is ignoring an answer you were given. It also destroys the property that makes the
report useful — that a fetch failure means something is actually wrong.

---

## What it costs

- **Every figure needs a source and a date.** Roughly a minute per figure, and it forecloses
  writing from memory.
- **Withholding will withhold things you wanted to publish.** That is the feature, and it
  will still be annoying.
- **The review queue needs someone.** An unattended pipeline generates a queue nobody reads,
  which is worse than no pipeline because it looks like diligence.

## What it does not do

No model, no retrieval, no generation. Nothing here decides what is true; it checks that
what someone already wrote still matches what the cited page says. Add a retrieval layer on
top if you like, but it should answer questions *over* this substrate, not replace it.

## Lifting it

`src/freshness/` depends only on the standard library, plus `pdftotext` from poppler if you
watch PDF sources. Supply anything with `.id`, `.value`, `.source`, `.verified` and
optionally `.support` and `.next_adjustment`, and anything with `.id`, `.url`, `.format`,
`.cadence` and `.fetch`. `tests/test_freshness.py` exercises it with no host-project
content and asserts it stays decoupled.
