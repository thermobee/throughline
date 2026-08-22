---
id: child-disability-benefit
name: Child Disability Benefit
short_name: CDB (child)
type: program
jurisdiction: federal
authority: Canada Revenue Agency
delivers: [monthly-payment]
gateway: false
last_verified: 2026-08-21
status: active
requires: [dtc, file-tax-return]
sequence_weight: 30
apply:
  route: "Paid automatically with the Canada Child Benefit once the child is approved for the DTC"
  source: cdb-child-canada-ca
third_party:
  who: "Medical practitioner, at the DTC stage only"
  produces: "Part B of Form T2201 for the child"
  ask_for: "For a child, ask the practitioner to compare the child to children of the same age without the impairment. That comparison is what the form is asking for."
surface_when:
  - q_dependent_child_disability: ["yes"]
claims: []
sources: [cdb-child-canada-ca]
---

## What it is

A monthly amount for families caring for a child under 18 with a severe and prolonged
impairment. It rides on the Canada Child Benefit.

## The important part

There is no separate application. Approve the child for the DTC and file a return, and
this follows. Families who have been told to "apply for the Child Disability Benefit"
are being sent to a door that does not exist; the door is the DTC.

## Note on the name

Distinct from the Canada Disability Benefit, which is for adults aged 18 to 64. The two
share an acronym in casual use and are routinely confused, including by staff.

## Amounts

Not yet verified in this tool. Check the CRA page before quoting a figure.
