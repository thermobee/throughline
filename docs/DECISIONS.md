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

### D12 — Stale figures are withheld, not shown *(Gap, s9)* — **partly superseded by D44**
The withholding behaviour stands. The 400-day predicate was replaced with
adjustment-date staleness for indexed figures. See D44.

### D12 (original text)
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
   — **resolved, see D48.** Moved into the content model as `satisfied_when`.


---

## 9. Implementing `DECISIONS-ON-OPEN-QUESTIONS.md`

Entries D43 onward carry out the owner's decisions of 2026-08-21. Each names the decision
it implements.

### D43 — D1 evaluated by static fetch, not by browser *(implements D1)*
The decision doc recorded that the Compass could not be evaluated from the author's
environment. It was reachable from the build environment, so it was evaluated: both sites
are server-rendered, and their content and shipped interface strings were retrieved and
read directly. Findings and the verdict are in `COMPASS-EVALUATION.md`.
**One question remains open and it is the deciding one:** whether the prerequisite edges
are populated for the disability benefits. That needs the client-side questionnaire driven
in a browser, which a static fetch cannot do.
**No content was authored under the block, and §8 was not rewritten.** Both wait on that
check.

### D44 — Adjustment-date staleness replaces age-based decay *(implements D5)*
`next_adjustment` added to the claim schema. A `volatile: annual` claim is stale the day
after its adjustment date passes without re-verification, regardless of age. Age-based
decay at 400 days is retained for `volatile: ad-hoc` only, where no adjustment date exists.
Validator: `volatile: annual` without `next_adjustment` is an error, as is a
`next_adjustment` that is not after the `verified` date.
Adjustment dates set: DTC amounts 2027-01-01, CDB indexed figures 2027-07-01, ODSP rates
2027-07-01, TDP program year 2027-08-01.

### D45 — Source URLs must be permalinks *(implements D7)*
Validator rejects URLs that resolve to a news index, publications listing, search result,
category browse, or bare domain root. Registry entries may set `permalink_exempt: true`
where a publisher genuinely offers no deep link; nothing currently uses it.
Retargeted: the 2026 DTC amounts now cite the Finance permalink; the $150 CDB supplement
now cites the ESDC programme page, replacing the Canada Gazette index.

### D46 — The clawback claim was corrected, not just its citation *(implements D8)*
The content asserted "all provinces and territories except Alberta". That was inaccurate
and was also a national claim in a tool that covers Ontario. Replaced with the
Ontario-specific fact — Ontario exempts the CDB as income, so it is not deducted from ODSP
— cited to the CBC article of 2025-05-28, whose text was confirmed to say so.
The page now states the scope of that claim explicitly rather than implying a national one.
**Not done:** the Disability Without Poverty clawback tracker was to be added as a
maintained secondary source. `disabilitywithoutpoverty.ca` returns HTTP 400 to the
pipeline's client, so it is recorded in `SOURCES.md` as wanted rather than registered with
a URL that cannot be fetched.

### D47 — ODSP figures updated and verified against source *(implements D9)*
$1,436/month confirmed directly on ontario.ca on 2026-08-21, which also confirmed the
"up to" framing. Components added as separate claims: $825 basic needs, $611 maximum
shelter. Effective 2026-07-01, next adjustment 2027-07-01.
The shelter cap is now on the page: the headline figure is a ceiling, not an entitlement,
and someone whose rent is below the cap receives their rent.
The figure is no longer withheld — it is current.

### D48 — `satisfied_when` moved into the content model *(implements D10)*
The three hardcoded mappings became frontmatter clauses reusing `surface_when`'s
structure. One evaluator now serves both, in Python and in JS, both reading the same
`graph.json`. `excluded_by` was folded into the same mechanism: a node is excluded when a
programme that supersedes it is already satisfied, which removed the second hardcoded node
id. A test asserts no node id appears in either evaluator module.

### D49 — PDF sources handled with `pdftotext`, not a Python library *(implements D12)*
Poppler's `pdftotext -layout` handles the tier-2 PDF sources. Chosen over pypdf or
pdfminer because it handles rate tables better and keeps the dependency list at three
packages; the trade is a system binary the homelab host must carry. The pipeline fails
loudly when it is absent rather than treating an unreadable source as unchanged. Column
padding is collapsed before hashing so a widened table column does not read as a content
change. Round-trip verified end to end.
**Not done:** none of the three PDFs were registered. Verified permalinks could not be
found for the ISAC rates sheet, the ISAC health benefits guide, or the TDP guide — the
ontario.ca TDP page links to no PDF, and ISAC's rates page 404s at the expected path.
Registering a guessed URL would be the exact failure this project exists to prevent, so
all three are recorded in `SOURCES.md` as wanted. The capability is built and waiting for
them.

### D50 — Unreviewed scripts are excluded from the build *(implements D6)*
Scripts carry `clinical_review: pending|approved`. The site skips any script that is not
approved, and program pages do not link to one. `build --include-unreviewed` renders them
for a reviewer; the flag is not for publishing. Both current scripts are withheld, and the
build says so on every run.

### D51 — English-only reframed as a gap *(implements D4)*
The About page and the site footer now say there is no French content and that this is a
limitation rather than a scope decision, naming that the established tools are bilingual
and that a French-speaking Ontarian gets nothing from this tool. The previous wording
presented it as deliberate scoping.

### D52 — Money regex bug found by the prose-figure rule *(incidental)*
`$400,` matched as a figure because the pattern accepted a trailing comma. This produced
false positives in the pipeline's figure diffing as well as in validation. Fixed to require
grouped thousands.

### D54 — A pipeline check that the cited page carries the figure *(new)*
Running the corrected registry surfaced that several claims cited pages carrying no
figures at all. Added `unsupported_claims()`: for every claim, compare its figures against
the snapshot of the page it cites and report any that do not appear. It runs in the
pipeline rather than the validator because it needs snapshots.
This is the strongest accuracy check in the system. It found five real defects on its
first run.

### D55 — Claims can declare their source unconfirmed *(new)*
`support: confirmed | unconfirmed` on a claim. Unconfirmed values are withheld from the
site regardless of dates, with a distinct reason, and may never be force-displayed.
Currently one: the 2026 DTC under-18 supplement of $6,032, which the Finance release does
not mention and which no CRA page states. The base amount and credit value were both
confirmed on that page.

### D56 — The CDB maximum was stale and is corrected *(new)*
Found by D54. Content asserted $200/month, which was the July 2025 to June 2026 figure.
The current maximum is **$204.20/month for July 2026 to June 2027**, confirmed on the CDB
amount page. Both income thresholds were confirmed there too.
Worth noting against D44: the adjustment-date rule would not have caught this on its own,
because the claim had been given a `next_adjustment` of 2027-07-01 when the adjustment it
had already missed was 2026-07-01. An adjustment date set from the calendar rather than
from the source is a guess. D54 is what caught it.

### D57 — Claims repointed to the pages that carry them *(new)*
Three sources added, because the obvious parent page carried no figures:
- `cdb-amount-canada-ca` for the CDB maximum and thresholds.
- `odsp-basic-needs-directive` and `odsp-shelter-directive` for the $825 and $611
  components. The directives are also the operative rules, so they are a better target
  than the summary page.

### D58 — Publisher bot blocks are declared, not evaded *(new)*
cbc.ca times out for the pipeline's identified bot client while serving browsers
normally. Presenting a browser user-agent would get around it. That is evading an access
control the publisher deliberately set, so the pipeline does not do it.
Sources may declare `fetch: manual`. Those are reported under "NOT MACHINE-READABLE —
re-verify these by hand" rather than as failures, so a real dead link stays visible.

### D59 — An unchecked claim must not look like a passing one *(found by CI)*
CI caught this, and it was a real defect rather than a flaky test. `unsupported_claims()`
skipped any claim whose source snapshot was missing. Snapshots are gitignored, so in CI
there are none, so the strongest accuracy check in the system silently verified nothing
and reported success.
Split into `check_claims_against_snapshots()` returning both unsupported and
**unverifiable** claims, with its own report section. A claim that was never checked is now
as visible as one that failed.
Both tests were rewritten to write their own snapshots into a temp directory, so they are
deterministic and test the same thing locally and in CI rather than depending on whether a
pipeline run happened to have been made first.

### D53 — Not done, and why
- **D2, clinic conversations.** Requires contacting people. Owner's call.
- **D3, domain.** Deferred by the decision doc itself until D1 returns.
- **§8 rewrite.** Conditional on the D1 outcome, which is not settled.
- **Approaching Prosper Canada.** Outward-facing. Owner's call.


---

## 10. Closed

### D60 — Project halted, 2026-08-22 *(resolves D1)*
The owner settled D1 from the Wayfinder's and Compass's own published content: the
prerequisite edges are populated, the gateway set is stated, retroactivity is covered, and
their figures are current. Outcome one under the pre-committed rule. Stop, and contribute
upstream.

Two findings corrected against this build's evaluation, both recorded in
`COMPASS-EVALUATION.md`: Q5 was wrong at the parent level, and DTC retroactivity is theirs
as well. The evaluation's method — static fetch only — was too narrow, and its
"capability confirmed, edge unconfirmed" conclusion was an artefact of that limit rather
than a finding about their product.

**What was deliberately not done on halting:**
- The three PDF permalink hunts (D49) and the $6,032 sourcing (D55) are abandoned. Both
  serve content that should not be authored.
- §8 of `build-doc.md` was not rewritten. There is no positioning left to rewrite it to.
- No niche was hunted for. The pre-committed rule exists precisely to stop a project
  surviving past the point where it should, and searching for a narrower surviving claim
  after the fact is how that happens.

**What survives:** the CDB clawback fear in Ontario. Neither of their tools names it, it is
a barrier rather than an information gap, and Ontario's news release of 27 May 2025 is a
primary source for the answer. Written up as `PROSPER-CANADA-NOTE.md`.

### D61 — No outreach, 2026-08-22
Nobody is being contacted. The note is held as an unsent draft so the finding is not lost;
it is not queued, and no part of this build will send it. If that changes it is an explicit
decision, and the note's placeholder permalink must be resolved and its claims re-checked
before it goes anywhere.

**Unverifiable from here:** the permalink for that Ontario release. `news.ontario.ca` is a
JavaScript application returning an identical shell for every path, including invented
ones, so a 200 proves nothing. The note carries a marked placeholder rather than a guessed
URL.


### D62 — Wind-down and salvage, 2026-08-22
Carrying out the wind-down instructions. Order as given: figure, README, extraction, freeze.

**No new life event, and none is coming.** The expansion plan — seniors, then caregivers,
then families with a disabled child — is three of the Benefits Wayfinder's twelve existing
starting points. Building any of them repeats the disability duplication once per life
event. The standing rule from here: **the duplication check runs before the content
authoring, not after it.**

**§1, the CDB figure.** Already correct on `main`: $204.20/month with
`next_adjustment: 2027-07-01`, corrected in `3e6b8e3` and merged in PR #2, caught at the
time by the claim-vs-source check. Re-verified live against the federal source on
2026-08-22 rather than taken on trust.
That re-verification found something new: **the federal page contradicts itself.** It
states the current monthly maximum while its calculation formula and every worked example
still subtract from the superseded annual base of $2,400. Three annual figures are in
circulation and none is citable — $2,400 (stated, superseded), $2,450.40 (monthly × 12,
stated nowhere), $2,450.00 (carried by the Wayfinder, matching neither). **No annual figure
is asserted.** Recorded in `SOURCES.md`.

**§2, the extraction.** `src/freshness/` now holds the mechanism, importing nothing from
this project. `src/throughline/pipeline/` is reduced to adapters supplying paths and
mapping the Corpus onto it. Two tests enforce the boundary: one fails if any file mentions
the host project, another if any mentions the domain. Both fired during the work and both
found real leaks. Technique written up in `FRESHNESS-PIPELINE.md` as documentation, with
the mistakes included — the guessed adjustment date and CI silently verifying nothing are
the two most useful things in it.

**§3, the README.** Rewritten to lead with the archive notice and to send anyone arriving
for help to the Wayfinder and the Compass. That is a redirect in a README, not outreach.

**§4, freeze.** Content, graph, questionnaire and tests left as they are. Tagged. The
clinical review gate stays on: both scripts remain `clinical_review: pending` and excluded
from every build. Since no review will be sought, they never ship. That is the correct
outcome, not an unfinished one.
