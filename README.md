# Throughline

**Archived, 2026-08-22. Not maintained. Do not rely on the figures in this repository.**

---

## If you are looking for help with a disability benefit

Go here instead. These are maintained, bilingual, and used by frontline workers across
Canada:

- **[Benefits Wayfinder](https://benefitswayfinder.org)** — benefits across twelve life
  situations, with prerequisites and what each one unlocks.
- **[Disability Benefits Compass](https://disability.benefitswayfinder.org)** — the
  disability-specific companion, including what to do if a Disability Tax Credit
  application is denied and how to help a practitioner complete the T2201.

Both are from Prosper Canada. Nothing in this repository is a substitute for either, and
the content here is no longer checked.

---

## What this is

A content graph and a freshness pipeline for federal and Ontario disability benefits.

Programs are one Markdown file each, carrying dependency edges and a `last_verified` date,
with a source URL and a verification date on every individual figure. A topological sort
over those edges produces an ordered sequence of actions rather than a list of programs. A
questionnaire runs in the browser against a static graph, so no answers are transmitted or
stored. A pipeline re-fetches every cited government page on a per-source cadence, diffs
it, and flags changes for human review without ever publishing.

## What happened

The landscape survey was run *after* the build rather than before it.

A hands-on evaluation found that the Benefits Wayfinder and the Disability Benefits
Compass already cover this ground: prerequisite and gateway sequencing, DTC-to-CDB
ordering, denial guidance, third-party scripting for the T2201, ten-year DTC
retroactivity, and current indexed figures. They are bilingual, funded, four years old,
and used by roughly 70,000 people.

The decision rule for that outcome had been committed in advance, before the evaluation
ran, and it said stop. The full evaluation, including where it was wrong and had to be
corrected, is in [`docs/COMPASS-EVALUATION.md`](docs/COMPASS-EVALUATION.md).

**Nobody has been contacted about any of this, and no outreach is planned.**

The lesson is cheap to state and was expensive to learn: **the duplication check belongs
before the content authoring, not after it.**

## What is still useful

[`src/freshness/`](src/freshness/) — the pipeline, extracted so it stands alone. It is not
specific to benefits, to Ontario, or to this project; a test fails if that changes.

The part worth having is `claims_against_snapshots`: it verifies that a cited page
*actually states* the value being claimed. Schema validation only confirms a claim is
well-formed, which can be true of a claim that is entirely false. On its first run this
found five real defects, including a figure sitting at a superseded value.

The technique is written up in
[`docs/FRESHNESS-PIPELINE.md`](docs/FRESHNESS-PIPELINE.md) as documentation, not as a
proposal to anybody.

## What the content is not

Not a maintained public resource. Not authoritative. Not checked after 2026-08-22.

Figures in this repository were correct when verified and carry the date they were
verified, but nothing is re-checking them now, and at least one is deliberately withheld
for lack of a confirmed source. The two third-party scripts — what to say to a physician
about the T2201, and to a health professional about the ODSP determination package —
**were never clinically reviewed and are excluded from every build.** That has not changed
and will not: an unreviewed script telling someone what to say about their own impairment
does not become safe because a project ended.

---

## Layout

```
build-doc.md            the original specification
content/                programs, sources, checks, questionnaire (frozen)
src/freshness/          the reusable pipeline — no domain knowledge
src/throughline/        content model, sequencing, validation, site
docs/
  COMPASS-EVALUATION.md    why this stopped
  FRESHNESS-PIPELINE.md    the technique, written up
  DECISIONS.md             every decision made during the build
  DECISIONS-ON-OPEN-QUESTIONS.md
  SOURCES.md               every source used, and what stayed unresolved
tests/                  55 tests, including browser/server parity
```

## Running it

```
make validate   # check the content layer
make test       # run the suite
make build      # validate, test, render into site/
make fresh      # freshness pipeline (network; never publishes)
```

## Privacy

The questionnaire runs in the browser against a static file. No answer is transmitted,
stored, or logged. There is no account and no linking to any government record.
