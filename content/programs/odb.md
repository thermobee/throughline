---
id: odb
name: Ontario Drug Benefit
short_name: ODB
type: program
jurisdiction: ontario
authority: Ministry of Health
delivers: [drug-coverage]
gateway: false
last_verified: 2026-08-21
status: active
requires: []
enabled_by: [odsp]
sequence_weight: 25
apply:
  route: "Automatic for ODSP and Ontario Works recipients and for everyone 65+. No application."
  source: drug-coverage-ontario-ca
third_party:
  who: "None"
  produces: "Nothing"
  ask_for: "Nothing. Bring the health card to the pharmacy."
surface_when:
  - q_odsp_status: [receiving]
  - q_ow_status: [receiving]
  - q_age_band: ["65plus"]
claims:
  - id: odb-auto-65
    label: Automatic coverage age
    value: "65 and over, for all Ontarians"
    kind: rule
    effective: "2026-08-21"
    volatile: ad-hoc
    source: drug-coverage-ontario-ca
    verified: "2026-08-21"
sources: [drug-coverage-ontario-ca]
---

## What it is

Ontario's public drug plan. Automatic, with no application, for anyone receiving ODSP or
Ontario Works, and for every Ontarian aged 65 and over.

## Why it appears here at all

Because people on ODSP sometimes do not know they already have it and pay out of pocket,
and because people who are 65+ but not on social assistance often assume drug coverage is
tied to disability status. It is not. Age alone is enough.

## If this does not apply

If you are neither on social assistance nor 65+, the equivalent is the
[Trillium Drug Program](/programs/tdp/), which is not automatic and does have a deadline.
