# Throughline

**Status: halted, 2026-08-22. Not in development, and should not be resumed as an
independent product.**

A hands-on evaluation found that Prosper Canada's Benefits Wayfinder and Disability
Benefits Compass already do this: prerequisite and gateway sequencing, DTC-to-CDB ordering,
denial guidance, third-party scripting for the T2201, ten-year DTC retroactivity, and
current indexed figures. They are bilingual, funded, four years old, and used by around
70,000 people. See [`docs/COMPASS-EVALUATION.md`](docs/COMPASS-EVALUATION.md).

The decision rule for that outcome was committed in advance, before the evaluation ran, and
it says stop and contribute upstream. One finding survives — the CDB clawback fear in
Ontario, which neither of their tools addresses — and it is written up in
[`docs/PROSPER-CANADA-NOTE.md`](docs/PROSPER-CANADA-NOTE.md).

**Nobody has been contacted and no outreach is planned.** That note is an unsent draft,
kept so the finding is not lost.

The code below works and the tests pass. It is kept as a record and because the freshness
pipeline may be worth contributing separately. No new content should be authored.

---

An ordered path through federal and Ontario disability programs.

There are two separate disability determinations in Ontario. They use different tests,
they are run by different governments, and they do not talk to each other. A person
approved for one is frequently eligible for the other and does not know it. This tool
exists to catch that, and to put the rest of the chain in the order it has to happen in.

Specification: [`build-doc.md`](build-doc.md). Everything else here implements it.

- [`docs/DECISIONS.md`](docs/DECISIONS.md) — every decision made and feature built
- [`docs/SOURCES.md`](docs/SOURCES.md) — every source material used

## Layout

```
build-doc.md            the specification
content/
  programs/*.md         one file per program, frontmatter + prose
  sources.yaml          the source registry, watched by the pipeline
  checks.yaml           cross-jurisdiction detections
  questions.yaml        the self-report questionnaire
  scripts/*.md          what to say to a doctor, an assessor, a caseworker
src/throughline/
  content.py            load and parse the content layer
  validate.py           refuses to publish unsound content
  graph.py              topological sort over declared dependencies
  checks.py             evaluate checks and surface programs
  site.py               static site renderer
  pipeline/             fetch, extract, diff, report
templates/, static/     the front end
tests/                  30 tests, including browser/server parity
deploy/                 hardened systemd units for the homelab pipeline
```

## Use

```
make validate   # check the content layer
make test       # run the suite
make build      # validate, test, then render into site/
make serve      # preview on :8000
make fresh      # freshness pipeline (network; never publishes)
make urls       # confirm every source URL resolves
```

Terminal questionnaire, no browser needed:

```
PYTHONPATH=src python3 -m throughline check \
  -a q_odsp_status=receiving -a q_dtc_status=never -a q_ontario=yes
```

## The rules this codebase enforces on itself

- No figure without a source id and a verification date. A test fails the build if a
  dollar sign appears anywhere in the Python.
- A figure unverified for more than 400 days is withheld from the site rather than
  quoted. A stale figure is worse than no figure.
- The build refuses to render if content validation fails.
- The pipeline may notice that a government page changed. It may not change content.
  Publishing is a human commit, always.
- Nothing here determines eligibility, gives tax or legal advice, or acts as the system
  of record. Every claim links out.

## Privacy

The questionnaire runs in the browser against a static file. No answer is transmitted,
stored, or logged. There is no account and no linking to any government record.

## Scope

v1 is federal programs plus the Ontario layer, one life event, English only. Not Quebec,
not other provinces, and no attempt to reach people outside the tax system.
