# D1 — Disability Benefits Compass evaluation

**Date:** 2026-08-21
**Method:** Static fetch and text extraction of the live sites. No browser, so the
client-side questionnaire flows were not driven. Every finding below is quoted from
markup actually retrieved on that date; where a question could not be settled by this
method, it says so instead of guessing.
**Sites examined:** `disability.benefitswayfinder.org` (the Compass) and
`benefitswayfinder.org` (the parent Benefits Wayfinder).

**Finding in one line: the sequencing model is already built, in the parent Wayfinder,
and the strings that render it ship in production.**

---

## Q1. Does it sequence, or does it list?

**Compass: it lists.** The Canada Disability Benefit page describes the benefit as "a
monthly benefit payment for persons with disability between the ages of 18-64 who have a
low income" and never states that DTC approval is required. "Disability Tax Credit"
appears on that page only inside the navigation dropdown. No prerequisite language
("must be approved", "before you apply", "first apply for") appears on the CDB, DTC, or
ODSP pages.

**Parent Wayfinder: it sequences.** The shipped interface strings include:

| Key | Value |
|---|---|
| `calloutTitlePrerequisite` | "Prerequisite(s) required" |
| `calloutPrerequisite` | "To get this benefit you need to first apply for the following benefit(s) if you're eligible:" |
| `calloutTitleGateway` | "This benefit leads to others" |
| `calloutGateway` | "Getting this benefit makes you able to get other related benefits, including" |
| `benefitUnlock` | "This benefit could unlock {{count}} benefit(s)" |
| `startingBenefits` | "Common starting benefits" |
| `benefitPriorityHigh` / `Medium` / `Low` | priority ranking |
| `benefitStatusReceiving` / `Interested` / `Removed` | per-benefit status tracking |

`benefitUnlock` is the gateway concept, counted, in the same shape Throughline renders as
"Gateway. Approval here opens 6 further programs." Prerequisites, unlocks, a starting set,
priority ranking and status tracking together are a sequencing model, not an inventory.

**What could not be verified:** whether the DTC → CDB edge is actually populated in their
benefit data. The strings are i18n labels retrieved from the landing page; the benefit
records that would carry the edges load through the client-side questionnaire, which a
static fetch cannot drive. So the *capability* is confirmed present in production; the
*specific edge* Throughline is built around is not confirmed either way.

**This is the one open thread, and it is small.** Someone driving
`benefitswayfinder.org/questionnaire` in a browser for ten minutes settles it.

## Q2. Does it publish negative information?

**Yes, thoroughly.** `/resource/if-your-dtc-application-is-denied/` is a substantial page
that tells users:

- "Many people get denied because the CRA needs more information."
- Three named routes after refusal: request for redetermination, formal objection within
  90 days, or reapply.
- Named reasons applications fail, including "there is not enough information about how
  your impairment affects your 'activities of daily living'" and, explicitly, that where
  there is more than one impairment "your doctor needs to describe their 'cumulative
  effects' — how they all work together to disable you."
- "Do not be discouraged if you are denied again. There is no limit to how many times you
  can reapply."

This is the §8 angle 3 argument — that only a non-government publisher will forecast
refusal and tell you to plan for review — and it is already occupied, in more depth than
Throughline's DTC page.

## Q3. Does it name the clawback fear?

**No.** Zero matches for clawback, deduction, or income-exemption language across the CDB,
DTC, ODSP, RDSP, About and Disclaimer pages of the Compass, and none on the parent
landing page.

## Q4. Does it script the third-party step?

**Yes, and more developed than ours.** The Compass carries a cluster of resources:

- "How you can help your medical practitioner complete the DTC medical form", which routes
  to Access RDSP's Restrictions questionnaire — a tool that compiles the user's answers
  "into documents for you to download, print, or email" to hand the practitioner with the
  T2201.
- "Disability Alliance BC — Sample Letter for Your Doctor".
- "Impact on daily living activities" and "Describe your disability", both aimed at the
  wording problem.
- "How to find a doctor or nurse practitioner who will work with you", which addresses a
  barrier Throughline does not cover at all.

It also handles the framing risk that D6 flags, by pointing at "restricted could either
mean you cannot do the activity or that it takes you a great deal longer to do it" rather
than coaching emphasis.

## Q5. Does it date its figures?

**No — but it mostly avoids figures.** No last-updated or last-verified date was found on
any page examined. Almost no dollar amounts appear on the programme pages at all; the only
one found across six pages was $90,000 on the RDSP page. They sidestep staleness by not
stating amounts rather than by dating them.

This is the one place Throughline's discipline is clearly ahead, and it is narrow.

---

## Verdict against the pre-committed rule

The rule in `DECISIONS-ON-OPEN-QUESTIONS.md` D1:

> **Yes to 1 and 2** → Throughline as an independent product is not justified. Approach
> Prosper Canada about contributing the sequencing model and the freshness pipeline
> upstream.

Q2 is an unambiguous yes. Q1 is a yes for the product family and unconfirmed for the
specific DTC → CDB edge.

**Read strictly, this is the first outcome, and the first outcome says stop and contribute
upstream.** The honest qualification is that Q1's confirmation is one browser session away
from being settled either way, and the whole judgment turns on it:

- If the prerequisite edges are populated for the disability benefits, this is outcome
  one. Throughline duplicates a funded, bilingual, four-year-old tool with 70,000 users.
- If the capability ships but the disability chain is not wired into it, this is outcome
  two: the differentiator narrows to ordered prerequisites plus dated claims, §8 gets
  rewritten, and the honest framing is that we are filling a gap in someone else's product.

Either way, "the join" as a general positioning is gone. A tool covering thirteen
provinces and territories plus the federal layer is not failing to cross the jurisdictional
seam.

**Recommendation:** do not author new content until the questionnaire is driven. It is a
ten-minute check and it decides whether this repository should exist.

**Not done here, deliberately:** no contact with Prosper Canada, and no §8 rewrite. Both
are decisions for the owner, not the build.
