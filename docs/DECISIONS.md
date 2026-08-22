# Decisions and features

Every decision made and every feature built while implementing `build-doc.md`.
`build-doc.md` is the specification. This file records what implementing it required.

Entries are append-only. When one is superseded, mark it and add a new entry rather than
editing history.

**Legend**
- **Spec** — the build doc settled it. Recorded here for traceability, not re-litigated.
- **Gap** — the build doc was silent. A default was chosen and is named below.
- **Deviation** — the build doc pointed one way and the implementation went another. Reasons given.

All entries dated 2026-08-21 unless noted.

---

## 1. Structure and tooling

### D1 — Content in git, one file per program *(Spec, s10.1, s10.2)*
`content/programs/*.md`, YAML frontmatter plus prose body. No database, no CMS.

### D2 — Sources in one registry, not per file *(Gap)*
The doc requires "a source URL per quantitative claim" but does not say where source
records live. Chose a single `content/sources.yaml`; content files reference sources by
id. Rationale: the freshness pipeline needs one list of URLs to watch with one cadence
each, and duplicating URLs across thirteen files guarantees they drift.
Cost: an indirection when reading a content file.

### D3 — Python + Jinja2 for the site generator *(Deviation, s10.4)*
The doc names Astro, Hugo, or Eleventy. Chose a ~200-line Jinja2 renderer in the same
Python package as the pipeline.
Reasons: the pipeline already parses the content and computes the topological sort, so an
SSG would re-implement that in a second language; Hugo is not installed here; Eleventy
adds a several-hundred-package npm tree to a project whose stated posture is minimal
dependencies. The doc's actual requirement — "static site generator over the content
files… neither a client-side framework nor a runtime" — is met.
Revisit if: the consumer front end needs interactivity beyond one questionnaire.

### D4 — Three runtime dependencies, standard library for the pipeline *(Gap)*
PyYAML, Jinja2, markdown-it-py. The freshness pipeline uses `urllib` and `html.parser`
only, so the unattended homelab process pulls in nothing.

### D5 — unittest, not pytest *(Gap)*
Zero test dependencies. The suite is small enough that pytest buys little.

### D6 — `throughline` CLI with five commands *(Feature)*
`validate`, `build`, `check`, `fresh`, `urls`. `check` runs the questionnaire in the
terminal, which is how a caseworker can sanity-check a rule without a browser.

---

## 2. Content model

### D7 — Node types: program, action, step *(Gap)*
The doc's sequence (s6) mixes programs with things that are not programs: "file a tax
return" and "apply retroactively for prior DTC years". Rather than force them into the
program shape or leave them out, all three types live in one graph, because the person
experiences them as one list.

### D8 — Two edge kinds: `requires` and `sequence_after` *(Deviation, s10.2)*
The doc specifies `requires: [dtc]`. Implemented that, plus a weaker `sequence_after`.
Reason: the DTC does not strictly require a filed return to *apply*, but doing it in the
other order is wrong advice. Collapsing both into `requires` would have made the tool
state a prerequisite that does not legally exist. The distinction shows in the UI:
`requires` renders as "cannot start yet", `sequence_after` only affects ordering.

### D9 — `excluded_by` for mutually exclusive programs *(Gap)*
ODSP recipients get the Ontario Drug Benefit automatically and should never be routed to
the Trillium Drug Program. Modelled as data on the node.

### D10 — `sequence_weight` as tie-break *(Gap)*
A topological sort has many valid orders. Without a deterministic tie-break, two builds
of identical content produce different pages and git diffs stop meaning anything. Ties
break by weight, then by id. Enforced by a test.

### D11 — Claims are structured, prose is not *(Feature, s7, s10.2)*
Every figure is a `claims:` entry with value, kind, effective date, source id, and a
verified date. Figures are never written into prose where they cannot be validated or
re-checked. A test greps the Python package for dollar signs and fails the build if one
appears in code.

### D12 — Stale figures are withheld, not shown *(Gap, s9)*
The doc says "a stale figure here is worse than no figure" but does not say what to do
with one. Chosen behaviour: past 400 days unverified, the site prints
"Withheld: not verified recently enough to quote" and links to the source. The value
stays in the content file with its provenance; it stops being asserted.
400 days ≈ two indexation cycles (January and July). Warning threshold at 210 days.
**This currently fires on one figure:** the ODSP single-person maximum
($1,408/month, July 2025), which the build doc itself flags as the oldest number in
scope. It is withheld on the live site until re-verified.

### D13 — Nothing invented *(Spec, s11)*
Where the build doc gives no figure (RDSP grant and bond amounts, Child Disability
Benefit amounts, CWB supplement thresholds, EHB/THB thresholds), the content says the
figure is not yet verified and links out. No number appears in this product that does
not trace to the build doc or to a source in the registry.

---

## 3. The questionnaire and the checks

### D14 — Self-report answers the open question about account linking *(Gap, s12 q1)*
Open question 1 asked whether the "one but not the other" check works without account
linking. **Decided: yes, by self-report.** Thirteen questions, no identifiers, no
account, no free text. Answers never leave the browser; the plan is computed client-side
against a static `graph.json`.
Consequence: the tool cannot verify anything a person tells it, which is consistent with
s7 — it surfaces and orders, it does not determine.

### D15 — Checks are data, not code *(Feature, s4)*
`content/checks.yaml`. Nine checks, the two critical ones being "on ODSP without the
DTC" and "holds the DTC but never applied to ODSP". A caseworker can correct a check's
wording in a pull request without touching Python, which is the whole premise of s3.

### D16 — An unanswered question never matches *(Gap)*
A blank questionnaire surfaces nothing rather than everything. Tested.

### D17 — Prerequisites are pulled into a plan even when not surfaced *(Feature, s6)*
If the questionnaire surfaces the CDB, the DTC and the tax return are inserted ahead of
it whether or not they surfaced on their own. This is the exact failure s6 describes.

### D18 — Satisfied prerequisites are shown as done, not hidden *(Gap)*
A caseworker needs to see that the tool accounted for a step, not wonder whether it
forgot. Struck through and dimmed rather than dropped.

### D19 — Checks are forbidden from asserting eligibility *(Feature, s7)*
A test greps every check's text for "you qualify", "you are eligible", and variants, and
fails the build if one appears.

### D41 — Prose may not assert a figure that is not a claim *(Gap, s7, s9)*
Found during the build: the ODSP page quoted $1,408/month in its prose while its own
claims table withheld that same figure as stale. A number written into prose is invisible
to the freshness pipeline and cannot be withheld when it ages.
Rule added to the validator: any dollar amount or percentage in a program's prose must
also exist as a dated, sourced claim on that node, and must not be stale. Prose may
repeat a figure; it may not be the only place one lives. Enforced by the validator and by
a test.

---

## 4. Accuracy machinery

### D20 — The build refuses to publish invalid content *(Feature, s11)*
`throughline build` runs the validator first and exits non-zero rather than rendering.
Nine rules, each traceable to a line in the build doc: sources resolve, claims are
sourced and dated, edges resolve, the graph is acyclic, questionnaire references are
answerable, third parties are named, every node links out, no orphan sources.

### D21 — Two implementations of the ordering, kept honest by a parity test *(Deviation)*
The topological sort exists in `graph.py` and again in `plan.js`, because the plan is
computed in the browser (D14) but tested in Python. Duplicated logic is a real risk, so
`tests/test_parity.py` runs both over the same fixtures under node and fails if they
disagree. Mutation-checked: reversing the JS tie-break makes it fail.
Accepted cost of not sending answers to a server.

### D22 — Fixtures are the build doc's own claims *(Feature)*
Each scenario in `tests/fixtures.py` cites the section of the build doc it protects. If
a scenario stops passing, the product has stopped doing something the doc promised.

---

## 5. Freshness pipeline

### D23 — Text extraction before hashing *(Gap, s10.3)*
Hashing raw HTML would flag every page every day on CSP nonces and cache-busters. Pages
are reduced to visible text with volatile tokens masked, then hashed.

### D24 — Figure changes are ranked above prose changes *(Feature, s9)*
The report extracts dollar amounts and percentages, diffs those sets separately, and puts
"FIGURES MOVED" at the top with the list of claims this tool currently asserts on the
strength of that page. A reviewer sees immediately what breaks.

### D25 — Per-source cadence, not a uniform crawl *(Spec, s9)*
`cadence` drives re-check intervals: continuous daily, indexed-amount pages weekly,
ad-hoc fortnightly, static quarterly.

### D26 — Non-zero exit means a human owes attention *(Gap)*
`fresh` exits 1 when anything changed or failed. The systemd unit treats exit 1 as
success, because it is a signal, not a fault. The pipeline has no write access to
`content/` and no deploy credentials: publishing is a human commit. (s10.3)

### D27 — `reviewed_sha256` is never set by the pipeline *(Feature)*
The manifest tracks both the current hash and the last human-reviewed hash. Only a person
advances the second one. This is what makes "never auto-publish" structural rather than
a matter of discipline.

### D28 — A dead source is reported as a broken citation *(Feature)*
Fetch failures are a distinct report section. **Currently one:** the CBC clawback
citation times out. See `SOURCES.md` "Unresolved".

---

## 6. Front end

### D29 — Independence notice on every page *(Spec, "On the name")*
"Not a government service" renders site-wide, above the content. The build doc calls this
a legal and trust problem rather than an aesthetic one, so it is not tucked into a footer.

### D30 — Visual language deliberately unlike a government site *(Gap)*
Warm neutral palette, no red or federal blue, no crest shapes, no maple leaf or trillium.
Following on from D29: a user must not mistake this for canada.ca or ontario.ca.

### D31 — Print styles are a feature, not polish *(Gap)*
Caseworkers print the third-party scripts and take them to appointments. Print rules
expand link URLs, suppress the questionnaire, and avoid breaking cards across pages.

### D32 — Every page names its own source file *(Feature, s3, s10.1)*
"Source file: `content/programs/cdb.md`. Wrong? Open a pull request against that file."
This is the correction loop the intermediary-first bet depends on, made literal.

### D33 — The site works without JavaScript, minus the personalised plan *(Gap)*
`/sequence/` renders the full canonical order server-side. The `<noscript>` path points
there.

### D34 — Named the site's canonical order "the sequence" *(Gap)*
Straight from s8 angle 2, "sequence over inventory".

---

## 7. Deviations and things not built

### D35 — Astro/Hugo/Eleventy not used
See D3.

### D36 — No vector store, no retrieval, no model in the loop *(Spec, s10.2, s11)*
The doc says retrieval over chunks is a later addition, not the foundation, and s11's
accuracy posture assumes a model that can decline to answer. Nothing in v1 generates
text, so there is nothing to ground and no declined-answer log yet. The content graph and
its validator are the foundation that layer would sit on.
Not built. Recorded so it is not mistaken for an oversight.

### D37 — Bilingual deferral is visible in the product *(Spec, s12 q3)*
The doc asks for English-only to be a named deliberate deferral rather than an oversight.
It is stated on `/about/` and in the site footer.

### D38 — Prescribed classes are described but not enumerated *(Gap)*
The build doc flags the prescribed-class route as high-value and low-awareness but does
not list the classes. Listing them from memory would be exactly the confidently-wrong
failure s11 names. The content explains what the route is, says why it matters, says the
tool does not list them, and links to the eligibility page.

### D39 — Hosting split declared, not provisioned *(Spec, s10.5)*
`deploy/` carries a hardened systemd service and timer for the homelab pipeline. The site
is a static directory, deployable to any CDN. No CDN account was created and nothing was
deployed: that is an outward-facing action and it is the owner's call.

### D40 — `throughline.ca` availability still unverified *(Spec, "On the name")*
Not checked. Registering a domain is a purchase, not a build step.

### D42 — Git initialised, nothing committed
`git init` was run, since s10.1 makes git the content store and the correction workflow.
No commit has been made: this code has not been reviewed yet.

---

## 8. Open questions still open

Recorded rather than silently defaulted.

1. **Existing navigators not surveyed** (s12 q2). Benefits Wayfinder and disability-sector
   non-profits were not checked for overlap. This is desk research, not construction, and
   it may change what v1 should contain. **Default taken:** built as though the gap is
   open.
2. **Intermediary tooling not validated** (s3, "what would change this decision"). No
   conversation with a Kitchener-area legal clinic has happened. The doc says two calls
   settle it. **Default taken:** built the intermediary-facing interface as specified.
3. **The 400-day staleness threshold is a judgment call** (D12). It is a guess at two
   indexation cycles plus slack. A caseworker's view on when a figure stops being quotable
   would be better than mine.
4. **Third-party script wording is unreviewed.** The T2201 and ODSP scripts tell people
   what to say to a clinician. They are written to ask for accurate description of a bad
   day, never for overstatement, but no clinician or clinic staffer has read them. They
   should not go in front of the public until one has.
5. **`_satisfied()` maps three prerequisites to questionnaire answers in code**
   (`graph.py`, and mirrored in `plan.js`). Every other rule in this system is data. This
   one is not, because it is the only place where "has this person already done it" needs
   interpreting. **Default taken:** left as code with the duplication covered by the
   parity test. If a fourth case appears, move it into the content model.
