---
id: odsp
name: Ontario Disability Support Program
short_name: ODSP
type: program
jurisdiction: ontario
authority: Ministry of Children, Community and Social Services
delivers: [monthly-income-support, health-benefits]
gateway: true
last_verified: 2026-08-21
status: active
requires: []
sequence_weight: 15
apply:
  route: "Single online intake shared with Ontario Works, followed by a separate medical determination"
  source: odsp-ontario-ca
third_party:
  who: "An approved health care professional"
  produces: "The Disability Determination Package"
  ask_for: >-
    Ask them to describe restrictions in working, caring for yourself, and taking part in
    community life as three separate things, because the test names all three. Ask them to
    state the expected duration explicitly. And ask for a copy of what they submit.
timeline:
  note: "The medical determination can take months. Start it before you need the money, and apply to the Trillium Drug Program in the meantime."
surface_when:
  - q_odsp_status: [never, unsure, denied]
    q_ontario: ["yes"]
    q_impairment_duration: [year-plus, unsure]
claims:
  - id: odsp-single-max
    label: Single-person maximum for basic needs and shelter
    value: "$1,408/month"
    kind: amount
    effective: "2025-07-01"
    volatile: annual
    source: odsp-ontario-ca
    verified: "2025-07-01"
    note: "Figure is from July 2025 and is the oldest headline amount in this tool. Verify before quoting."
sources: [odsp-ontario-ca, odsp-eligibility-ontario-ca, odsp-ddp-ontario-ca, odsp-directives-ontario-ca]
---

## What it is

Ontario's income support program for people with disabilities: a monthly payment, plus
drug, dental, vision, and assistive-device coverage. The health coverage is often worth
more than the cash and is the reason to apply even when the cash amount looks marginal.

## A different test from the DTC

Substantial impairment expected to last a year or more, causing substantial restriction
in the ability to work, care for oneself, or take part in community life. Ontario runs
this test. The CRA runs a different one for the DTC. **Neither government tells the other
what it decided.**

Holding one and not the other is the single most common thing this tool is built to catch.
Receiving ODSP does not affect DTC eligibility and does not remove the need to apply for it
separately.

## How to apply

One online intake, shared with Ontario Works. Then a **separate medical determination**
that can take months.

Two consequences worth saying out loud:

1. Start the medical half early. It is the long pole, and nothing about it speeds up later.
2. While it is pending, prescription costs are not covered by this program. That is what
   the Trillium Drug Program is for.

## The prescribed-class route

There is a route into ODSP income support that **bypasses disability adjudication
entirely** for people in certain prescribed classes. No determination package, no
months-long medical review.

Awareness of this route is low, including among people who apply. If it applies, it changes
the entire shape of the application. Check the eligibility page before starting the medical
process, not after.

This tool does not attempt to list the prescribed classes, because they change and getting
them subtly wrong here would be worse than not saying them. Read the source page.

## Amount

The single-person maximum for basic needs and shelter is the headline number people ask
for first, and it is also the oldest figure in this tool. It has not been re-verified
recently enough to quote, so it is withheld here rather than stated and wrong. Take it
from the ontario.ca page below.
