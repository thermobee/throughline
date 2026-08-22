---
id: dtc-retroactive
name: Claim prior years of the DTC
short_name: Retroactive DTC
type: action
jurisdiction: federal
authority: Canada Revenue Agency
delivers: [reassessment, refund]
gateway: false
last_verified: 2026-08-21
status: active
requires: [dtc, file-tax-return]
sequence_weight: 40
apply:
  route: "Form T1-ADJ, or the change-return function in CRA My Account"
  form: T1-ADJ
  source: t1adj-canada-ca
third_party:
  who: "Medical practitioner, only if the approval years need to be extended backwards"
  produces: "Confirmation on Form T2201 of the year the impairment began"
  ask_for: "Ask the practitioner to state the earliest year the restriction applied, not just the current year. This single line is what determines how far back the claim reaches."
surface_when:
  - q_dtc_status: [approved]
claims:
  - id: dtc-retro-years
    label: Prior tax years that can be requested
    value: "Up to 10"
    kind: rule
    effective: "2026-08-21"
    volatile: ad-hoc
    source: dtc-canada-ca
    verified: "2026-08-21"
sources: [dtc-canada-ca, t1adj-canada-ca]
---

## What it is

A DTC approval is not only forward-looking. Up to ten prior tax years can be requested,
and the CRA will reassess them.

## Why it is on this list

Most people approved for the DTC claim forward only, because the approval letter is
about the current year and nothing prompts them to look back. This is one of the two
highest-value corrections this tool exists to make.

## How

Form T1-ADJ for each year, or the change-return function in CRA My Account. The
practitioner's statement of the year the impairment began sets the reach. If that line
says "current year" when the restriction has existed for eight, the other nine years are
gone for no clinical reason.

## Sequencing

There is no point doing this before approval. Do it immediately after.
