---
id: ehb-thb
name: Extended Health Benefit and Transitional Health Benefit
short_name: EHB / THB
type: program
jurisdiction: ontario
authority: Ministry of Children, Community and Social Services
delivers: [health-coverage]
gateway: false
last_verified: 2026-08-21
status: active
requires: [odsp]
sequence_weight: 45
apply:
  route: "Raised with the ODSP caseworker at the point income makes the file ineligible"
  source: odsp-health-benefits-ontario-ca
third_party:
  who: "The ODSP caseworker"
  produces: "Continuation of health coverage after income support ends"
  ask_for: >-
    Ask before the file closes, not after. Ask specifically which of the two applies and
    what the review date is. Put the question in writing.
surface_when:
  - q_odsp_status: [receiving]
    q_leaving_odsp_for_work: ["yes"]
claims: []
sources: [odsp-health-benefits-ontario-ca, odsp-working-ontario-ca]
---

## What it is

Two exit-path programs that keep health coverage in place for people whose income has
made them ineligible for ODSP income support.

## Why this page exists

People leaving ODSP for work are the population that reliably falls through the gap. The
income arrives, the file closes, and the drug and dental coverage goes with it, often
without anyone naming the alternative. The financial logic of taking the job can invert on
the coverage alone.

## The one instruction

**Ask before the file closes.** This is a timing problem more than an eligibility problem.
Once coverage lapses, restoring it is a different and slower conversation.

## Amounts and thresholds

Not yet verified in this tool. The ODSP health and disability benefits page is the source.
