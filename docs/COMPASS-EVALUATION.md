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

---

# RESOLVED, 2026-08-22 — outcome one

The owner settled Q1 from the sites' own published content. **The edges are populated.**

- The **parent Wayfinder's CDB page** states the benefit supports working-age persons with
  disabilities **who have been approved for the Disability Tax Credit**, and that those
  approved receive a letter with an application code and instructions. That is the
  DTC → CDB prerequisite, in production.
- The **Compass DTC introduction** states the gateway from the other side: the DTC can open
  the door to other programs, it is required to open an RDSP, and it may lead to the Canada
  Workers Benefit disability supplement and the Child Disability Benefit. That is the
  gateway set.

**Where this evaluation was wrong.** It checked the Compass CDB page, found no prerequisite
language, and did not check the parent Wayfinder's CDB page, where the prerequisite lives.
The method — static fetch of the pages a static fetch could reach — was too narrow, and the
conclusion "capability confirmed, specific edge unconfirmed" was an artefact of that, not a
finding about their product.

**Two further corrections, both against us.**

1. **Q5 was wrong at the parent level.** They do state amounts. Their CDB page carries
   $204.20 per month and $2,450.00 annually, July to June. The claim that they sidestep
   staleness by omitting figures held only for the Compass pages sampled.
2. **DTC retroactivity is theirs too.** Their eligibility page tells users that if they did
   not know about the DTC in the previous ten tax years they may be able to get money back,
   sometimes as much as $15,000. This was the second-highest-value detection in the build
   doc, in §4.

**One correction to the record, in the other direction.** The note that "our claim still
says $200" describes the state before commit `3e6b8e3`. The pipeline's claim-vs-source
check caught that figure sitting at the superseded launch value and it was corrected to
$204.20 on 2026-08-21, merged in PR #2. Both tools now carry the same current figure. That
does not change the verdict; it is only the log being accurate.

## Verdict

Sequencing, gateway framing, denial guidance, third-party scripting, retroactivity and
current figures are all theirs. Against the pre-committed rule this is **outcome one: stop,
and contribute upstream.**

**The clawback fact is the one thing that survives.** Nothing on their pages names it, and
it is a real barrier rather than an information gap: ISAC's executive director reported
hearing from people across Ontario who feared the federal benefit would reduce their
provincial supports. Ontario's news release of 27 May 2025 states the government intends to
exempt the CDB as income, so recipients see no reduction in provincial payments, covering
ODSP, Ontario Works and ACSD.

It is written up as a note in `PROSPER-CANADA-NOTE.md`. **No one is being contacted.**
The note is held as a draft, unsent, with no outreach planned.
