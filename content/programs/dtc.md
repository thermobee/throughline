---
id: dtc
name: Disability Tax Credit
short_name: DTC
type: program
jurisdiction: federal
authority: Canada Revenue Agency
delivers: [tax-reduction, gateway-status]
gateway: true
last_verified: 2026-08-21
status: active
requires: []
sequence_after: [file-tax-return]
sequence_weight: 10
apply:
  route: "The CRA digital DTC application form, or by mail"
  form: T2201
  not_via: "The 'submit documents' section of a CRA account. Applications sent that way are not processed as DTC applications."
  source: dtc-canada-ca
third_party:
  who: Medical practitioner
  produces: "Part B of Form T2201"
  ask_for: >-
    Ask them to describe your impairment on your worst days, not your average day, and to
    state how long the restriction has already lasted and is expected to last. Ask them to
    complete the cumulative-effects section if no single activity is markedly restricted on
    its own. See the T2201 script.
timeline:
  note: "CRA processing time varies. The medical practitioner's turnaround is usually the longer half."
satisfied_when:
  - q_dtc_status: [approved]
surface_when:
  - q_dtc_status: [never, unsure, denied]
claims:
  - id: dtc-base-2026
    label: Base disability amount, 2026
    value: "$10,341"
    kind: amount
    effective: "2026-01-01"
    volatile: annual
    next_adjustment: "2027-01-01"
    source: finance-release-2026-05-29
    verified: "2026-08-21"
  - id: dtc-federal-credit-2026
    label: Federal credit value at the 14% rate, 2026
    value: "$1,448"
    kind: amount
    effective: "2026-01-01"
    volatile: annual
    next_adjustment: "2027-01-01"
    source: finance-release-2026-05-29
    verified: "2026-08-21"
  - id: dtc-child-supplement-2026
    label: Supplement for applicants under 18, 2026
    value: "$6,032"
    kind: amount
    effective: "2026-01-01"
    volatile: annual
    next_adjustment: "2027-01-01"
    source: finance-release-2026-05-29
    verified: "2026-08-21"
    # The Finance release carries the $10,341 base and the $1,448 credit but not this
    # figure, and neither CRA page states any amount. Withheld until sourced.
    support: unconfirmed
    note: "Cited source not confirmed to carry this figure. See docs/SOURCES.md."
  - id: dtc-t2201-version-cutoff
    label: Oldest accepted printing of Form T2201
    value: "2023 printing or later"
    kind: rule
    effective: "2026-09-08"
    volatile: ad-hoc
    source: t2201-canada-ca
    verified: "2026-08-21"
    note: "Versions printed before 2023 are not accepted as of 2026-09-08."
sources: [dtc-canada-ca, t2201-canada-ca, finance-release-2026-05-29]
---

## What it is

A non-refundable federal tax credit for people with a severe and prolonged impairment.
It reduces tax owed. It does not pay money on its own.

That is not why it matters. **The DTC is the gate.** Approval is what makes the Canada
Disability Benefit, the RDSP, the Child Disability Benefit, the Canada Workers Benefit
disability supplement, and Ontario's provincial disability amount reachable at all.
One approval, five doors. Nothing else in this chain has that shape.

## The test

Severe and prolonged impairment: markedly restricted in a basic activity of daily
living, or receiving life-sustaining therapy. This is a *different test* from ODSP's,
run by a different government. Being approved or refused for one tells you very little
about the other.

## How to apply

Through the CRA's digital DTC application form, or by mail. **Not** through the
"submit documents" area of a CRA account, which does not route to the DTC program.

If you use a paper form, check the printing date. Copies printed before 2023 are not
accepted as of 2026-09-08, and a form filled out by a doctor on an obsolete printing is
a wasted appointment.

## What to expect, plainly

Expect a refusal on the first attempt to be a realistic outcome, not a verdict. A
meaningful share of successful claims are approved on second review, and this is most
pronounced for mental health conditions and for impairments whose severity comes from
several restrictions adding up rather than one dominant one. Plan for a review from the
start: keep a copy of the completed T2201, and note the date it was sent.

Government pages will not tell you this. They cannot forecast their own refusal rates.

## The most commonly missed thing

Approval can be applied backwards. See [retroactive DTC years](/programs/dtc-retroactive/).
