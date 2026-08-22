---
id: file-tax-return
name: File a tax return
short_name: Tax return
type: step
jurisdiction: federal
authority: Canada Revenue Agency
delivers: [prerequisite]
gateway: false
last_verified: 2026-08-21
status: active
requires: []
sequence_weight: 0
apply:
  route: "Any CRA-certified filing method, or a free CVITP clinic if income is modest"
  source: dtc-canada-ca
third_party:
  who: "None required, though a CVITP volunteer can file it at no cost"
  produces: "A filed and assessed return for each year"
  ask_for: "Ask the clinic to confirm which years are outstanding before filing."
satisfied_when:
  - q_filed_return: ["yes"]
surface_when:
  - q_filed_return: ["no", unsure]
claims: []
sources: [dtc-canada-ca]
---

## What it is

Not a benefit. The gate in front of almost all of them. Nearly every CRA-delivered
benefit is calculated from an assessed return, and income-tested provincial and federal
programs cannot pay what they cannot compute.

## Why it comes first

The Canada Disability Benefit is income-tested on adjusted family net income. The
Canada Workers Benefit disability supplement is a credit claimed on the return itself.
Retroactive Disability Tax Credit years are adjustments *to* filed returns; there is
nothing to adjust if nothing was filed.

## What to expect

Filing several outstanding years at once is normal and is not penalised where a refund
is owed. Do not let the size of the backlog become the reason it never happens.

## Scope note

This product does not attempt to reach people who are outside the tax system
altogether. That is a different failure with a different fix, and Ottawa is already
moving on it. This step exists so that people who *are* reachable are not sent to
apply for a benefit that cannot be computed for them.
