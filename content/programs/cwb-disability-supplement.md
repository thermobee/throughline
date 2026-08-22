---
id: cwb-disability-supplement
name: Canada Workers Benefit disability supplement
short_name: CWB supplement
type: program
jurisdiction: federal
authority: Canada Revenue Agency
delivers: [refundable-credit]
gateway: false
last_verified: 2026-08-21
status: active
requires: [dtc, file-tax-return]
sequence_weight: 30
apply:
  route: "Claimed on the tax return"
  source: cwb-canada-ca
third_party:
  who: "None"
  produces: "Nothing"
  ask_for: "If a volunteer or preparer files the return, tell them the DTC is approved. The supplement is easy to miss otherwise."
surface_when:
  - q_dtc_status: [approved]
    q_working_income: ["yes"]
claims: []
sources: [cwb-canada-ca]
---

## What it is

A supplement on top of the Canada Workers Benefit for people with working income who are
approved for the DTC. Refundable, which means it pays out even when no tax is owed.

## Where it goes wrong

It is claimed on the return, so it is lost silently by anyone who was approved for the DTC
after their return was filed, or whose preparer did not know about the approval. Say it out
loud at filing time.

## Amounts

Not yet verified in this tool. Thresholds are revised annually.
