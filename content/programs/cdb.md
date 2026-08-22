---
id: cdb
name: Canada Disability Benefit
short_name: CDB
type: program
jurisdiction: federal
authority: Employment and Social Development Canada
delivers: [monthly-payment]
gateway: false
last_verified: 2026-08-21
status: active
requires: [dtc, file-tax-return]
sequence_weight: 20
apply:
  route: "Application to Service Canada, after DTC approval is in hand"
  source: cdb-canada-ca
third_party:
  who: "None beyond the DTC step"
  produces: "Nothing further"
  ask_for: "The medical work was done at the DTC stage. Nothing new is needed here."
timeline:
  note: "Back payments reach up to 24 months from the application date, so the application date itself is worth money."
surface_when:
  - q_dtc_status: [approved, applied-waiting]
    q_age_band: ["18-64"]
claims:
  - id: cdb-max-monthly
    label: Maximum monthly amount at launch
    value: "$200/month"
    kind: amount
    effective: "2025-07-01"
    volatile: annual
    source: cdb-canada-ca
    verified: "2026-08-19"
    note: "Indexed."
  - id: cdb-age-range
    label: Age range
    value: "18 to 64"
    kind: rule
    effective: "2025-06-01"
    volatile: ad-hoc
    source: cdb-canada-ca
    verified: "2026-08-19"
  - id: cdb-threshold-single
    label: Income threshold, single person
    value: "$23,000 adjusted family net income"
    kind: amount
    effective: "2025-07-01"
    volatile: annual
    source: cdb-canada-ca
    verified: "2026-08-19"
  - id: cdb-threshold-couple
    label: Income threshold, couple
    value: "$32,500 adjusted family net income"
    kind: amount
    effective: "2025-07-01"
    volatile: annual
    source: cdb-canada-ca
    verified: "2026-08-19"
  - id: cdb-backpay-window
    label: Back payment window
    value: "Up to 24 months from application, and never for a month before June 2025"
    kind: rule
    effective: "2025-06-01"
    volatile: ad-hoc
    source: cdb-canada-ca
    verified: "2026-08-19"
  - id: cdb-150-supplement
    label: One-time supplement toward the cost of DTC certification
    value: "$150"
    kind: amount
    effective: "2026-09-01"
    volatile: ad-hoc
    source: canada-gazette-ii-cdb
    verified: "2026-08-21"
    note: "Paid automatically to CDB recipients. No separate application."
sources: [cdb-canada-ca, canada-gazette-ii-cdb, cbc-clawback-2025-06-20]
---

## What it is

A monthly federal payment for people aged 18 to 64 who hold the Disability Tax Credit.
Established by the Canada Disability Benefit Act, in force 2024-06-22, with regulations
in force 2025-05-15. First month of eligibility was June 2025 and first payments went out
in July 2025.

## The prerequisite that trips people

**DTC approval must already be in hand.** Federal pages list the DTC and the CDB as
neighbouring items, which reads as though they are two options. They are not. Applying
here without DTC approval fails.

If the DTC application is still in progress, the useful action today is chasing that,
not this.

## The fear, named

Many Ontarians do not apply because they expect ODSP to claw the money back.

**In Ontario it will not.** Every province and territory except Alberta pledged not to
reduce their own disability benefits against the CDB. If a fear of losing ODSP income is
the reason this application has not been made, that reason does not hold here.

## Timing is money

Back payments reach up to 24 months from the date of application, and never cover a month
before June 2025. Every month of delay past that 24-month reach is permanently lost. This
is the one place in the chain where a slow week has a price tag.

## The supplement

A one-time $150 payment takes legal effect 2026-09-01, paid automatically to CDB
recipients, intended to offset what a doctor charges to complete the DTC certification.
It is not applied for and it is not a reason to delay anything.
