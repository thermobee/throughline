# Throughline — Decisions on Open Questions

**Date:** 2026-08-21
**Status:** Decisions, not suggestions. Where something is blocked or undecidable, that is stated explicitly rather than resolved by guessing.
**Companion to:** build-doc.md

---

## 0. BLOCKING — read before doing anything else

**A near-identical tool already exists and was not found before construction started. This is my error, not the build agent's.**

**Disability Benefits Compass**, by Prosper Canada, launched November 2022 as a companion to the Benefits Wayfinder. Specifically for people with disabilities, specifically for navigating disability income support applications. Built with Disability Alliance BC. Over 70,000 users as of May 2024. Bilingual. Used by frontline service providers across Canada. Funded by a renewed 3-year, $3 million TD sponsorship.

That is the same life event, the same intermediary-first audience, and the same problem, with more funding and a four-year head start.

**No further content authoring until D1 is complete.** Pipeline hardening, schema work, and the fixes in D5–D12 may proceed — they are useful under every outcome.

---

## D1. Is there an existing navigator already doing this? (§12 q2)

**DECISION: Blocking. Evaluate the Disability Benefits Compass hands-on before authoring more content.**

This cannot be settled by more searching. It requires using the tool at `disability.benefitswayfinder.org` and answering five questions:

1. **Does it sequence, or does it list?** Does it state that DTC approval must precede a CDB application, or present both as options? This is the single most important question — the topological ordering is Throughline's core claim.
2. **Does it publish negative information?** Does it anywhere tell a user to expect a first-attempt DTC refusal and plan for review?
3. **Does it name the clawback fear?** Not "the CDB supplements provincial programs," but "you are afraid ODSP will claw this back, and in Ontario it will not."
4. **Does it script the third-party step?** Does it say what to ask a physician to write on Form T2201?
5. **Does it date its figures?** Is there a visible last-verified date, and does it withhold stale values?

**Three outcomes, decided in advance so the evaluation cannot be rationalised afterward:**

- **Yes to 1 and 2** → Throughline as an independent product is not justified. Approach Prosper Canada about contributing the sequencing model and the freshness pipeline upstream. This is the better outcome for the stated goal, which is that people get their money, not that this repository exists.
- **No to 1, yes to some of 2–5** → the differentiator narrows to dependency sequencing plus the freshness discipline. Continue, but rewrite §8 of build-doc.md: the positioning is no longer "the join" in general, it is specifically ordered prerequisites and dated claims.
- **No to 1 and 2** → proceed as scoped, and the §8 positioning stands.

**Do not skip to "ours is better." Assume it is good until the evaluation says otherwise.**

---

## D2. Do intermediaries already have adequate tooling? (§3)

**DECISION: Fold into a single round of conversations, combined with D6. Do not treat as three separate errands.**

The same people answer all three questions. Approach a community legal clinic and a CVITP-affiliated tax clinic in Waterloo Region with three questions in this order:

1. Do you already use the Benefits Wayfinder or Disability Benefits Compass? If yes, what does it not do for you?
2. Would a tool that orders the steps by prerequisite change your workflow?
3. Would you read a script we give people to take to their doctor, and tell us if it is unsafe?

Question 1 is the important one and must come first — it will likely settle D1 faster than the hands-on evaluation does.

---

## D3. Is throughline.ca available?

**DECISION: Register it if available, but it does not block anything, and hold the naming constraints regardless.**

Availability could not be verified from my environment. If taken, the alternates in build-doc.md stand in order: Stepwise, Keystone, Next Right Thing.

**Deferred:** do not register until D1 returns. If the outcome is "contribute upstream," a domain is a sunk cost for a project that should not exist separately.

---

## D4. Bilingual deferral framing (§12 q3)

**DECISION: Keep English-only for v1, but change the framing on the About page.**

The current wording presents it as a deliberate scoping choice. That was defensible when we believed the field was empty. The nearest comparator is bilingual and funded to remain so, which makes English-only a competitive limitation rather than a clean scope decision.

**Action:** rewrite the About and footer text to say the tool is English-only in v1 and that French is a known gap, not a considered exclusion. Do not claim it as a virtue.

---

## D5. When does a figure stop being quotable?

**DECISION: 400 days is the wrong predicate, not the wrong number. Replace age-based staleness for `volatile: annual` with adjustment-date staleness.**

These figures do not decay gradually. They change on known dates:

| Class | Adjustment |
|---|---|
| ODSP rates | Every July 1 |
| DTC amounts | Every January |
| CDB maximum and thresholds | Indexed, July |
| TDP program year | August 1 |

**Schema change:** add `next_adjustment: YYYY-MM-DD` to every claim with `volatile: annual`. A claim becomes stale the day after `next_adjustment` passes without re-verification, regardless of age.

Under the current rule, ODSP's figure went stale at 416 days. Under this rule it would have been flagged on 2 July 2026 — the day after the increase it missed.

**Keep age-based decay for `volatile: ad-hoc` only**, where there is no known adjustment date. 400 days is fine there.

**Validator addition:** a claim marked `volatile: annual` with no `next_adjustment` is an error, not a warning. An unknown adjustment date means the freshness pipeline cannot do its job for that figure.

---

## D6. Clinical review of the third-party scripts

**DECISION: I cannot make this call, and neither can the build agent. The scripts stay unpublished until a clinician or clinic staffer reads them.**

This is not caution for its own sake. The T2201 script tells a person what to say to a physician about their own impairment. Getting the framing wrong in either direction causes real harm: coach too hard and you have encouraged overstatement on a federal form; coach too softly and the application fails on exactly the "worst day versus average day" distinction the script exists to address.

Neither of us has the standing to certify that. No amount of careful drafting substitutes for a clinician reading it.

**Action:** gate both scripts behind a build flag, excluded from the published site, until reviewed. Combine the ask with D2.

---

## D7. Two figures rest on index pages, not permalinks

**DECISION: Fixed. Use these.**

- **2026 DTC amounts** ($10,341 base, $1,448 federal credit, $6,032 under-18 supplement):
  `https://www.canada.ca/en/department-finance/news/2026/05/secretary-of-state-long-highlights-actions-to-make-it-easier-to-access-the-disability-tax-credit.html`
- **$150 CDB supplement** (effective 2026-09-01): the ESDC programme page, which describes the regulatory amendment directly:
  `https://www.canada.ca/en/employment-social-development/programs/disability-benefit.html`

**Validator addition:** reject source URLs that resolve to an index, listing, or search page. A citation that requires the reader to go hunting is not a citation.

---

## D8. The clawback fact has no working citation

**DECISION: Replace the source *and* correct the claim. The current wording is inaccurate.**

**The claim is wrong as written.** "All provinces and territories except Alberta" overstates it — Disability Without Poverty's clawback tracker records Alberta as having declared a clawback and Northwest Territories as not having confirmed. Alberta's own programme structure also changed in July 2026.

**The national framing was never the right claim for an Ontario tool.** Replace it with the Ontario-specific fact, which is stronger, directly sourced, and all a user in Ontario needs:

- **Source:** CBC, 2025-05-28, "Ontario won't claw back federal disability benefit"
  `https://www.cbc.ca/news/canada/ottawa/ontario-won-t-claw-back-federal-disability-benefit-1.7538517`
- **Claim:** Ontario announced it will exempt the CDB as income, so recipients do not have it deducted from ODSP.

**Add as a secondary, maintained source:** Disability Without Poverty's CDB clawback tracker. A maintained tracker is a better freshness target than a dated news article, and this fact drives a check.

**Also fix:** the applications-open article permalink is
`https://www.cbc.ca/news/politics/canada-disability-benefit-program-applications-1.7567191`

---

## D9. ODSP's $1,408/month needs re-verification

**DECISION: The figure is now $1,436/month. Update and re-verify.**

- **Single maximum, basic needs and shelter combined:** $1,436/month
- **Components:** $825 basic needs + $611 maximum shelter
- **Effective:** 2026-07-01, a 1.9% inflation adjustment
- **`next_adjustment`:** 2027-07-01

**Add a source:** the Income Security Advocacy Centre publishes an annual OW/ODSP/OCB rates sheet as a single dated PDF. For rate figures this is a better freshness target than the ontario.ca programme page, because it is versioned, dated, and published on a predictable cadence.

**Content note for the ODSP page:** the shelter component is capped at actual housing cost. Someone paying $400 rent receives $400, not $611. The headline figure is a maximum, not an entitlement, and presenting it without that qualifier misleads.

---

## D10. `_satisfied()` lives in code, not data

**DECISION: Move it into the content model now, not when a fourth case appears.**

Add `satisfied_when:` to node frontmatter, mirroring the existing `surface_when:` clause structure. The three current mappings become data. Delete the duplicated logic in Python and JS in favour of one evaluator over the clause.

**Rationale:** the fourth case is not hypothetical. Any second life event — the seniors chain being the obvious next one — introduces new prerequisite-satisfying programmes immediately. Doing this now costs an afternoon; doing it later means migrating live content.

---

## D11. No retrieval, no vector store, no model in the loop (§10.2, §11)

**DECISION: Confirmed. This is the right v1 boundary. Hold it.**

Nothing in v1 generates text, so there is nothing to ground and no hallucination surface. The content graph and validator are the substrate any future retrieval layer would sit on, and building them first is the correct order.

**Standing constraint:** eligibility determination and figures never come from a model. If a retrieval layer is added later, it answers free-text questions *over* the content graph — it does not decide sequencing, and it does not state amounts.

---

## D12. PDF sources named in §9 aren't in the registry

**DECISION: Add all three. Tier-2 PDF handling is now on the critical path, not deferred.**

1. **ISAC OW/ODSP/OCB rates sheet** — now a primary source for D9. Annual, dated, predictable.
2. **Trillium Drug Program guide** — the deductible mechanics live here, not on the web page.
3. **ISAC Guide to Health Benefits in Ontario** — covers the EHB/THB exit paths.

These were deferred as engineering work. D9 demonstrated that the most volatile figure in the Ontario layer is best sourced from a PDF, so the deferral no longer holds.

---

## What I could not decide, and why

**D6, clinical safety of the scripts.** Requires a clinician. Not a judgment call, an expertise gap.

**D1, whether the Compass covers this.** Requires using the tool. I can't browse it, and deciding from press releases is exactly the sourcing failure this project exists to fix.

Everything else above is decided.

---

## Order of work

1. **D1** — evaluate the Compass. Blocks content authoring.
2. **D9, D8, D7** — the content corrections. Do these regardless of D1's outcome; they are wrong right now.
3. **D5, D10** — schema changes. Cheap now, expensive later.
4. **D12** — PDF sources into the registry.
5. **D2, D6** — one round of clinic conversations.
6. **D4, D3** — framing and domain. Lowest stakes.
