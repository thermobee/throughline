---
id: rdsp
name: Registered Disability Savings Plan
short_name: RDSP
type: program
jurisdiction: federal
authority: Employment and Social Development Canada / Canada Revenue Agency
delivers: [savings-vehicle, matching-grant, income-tested-bond]
gateway: false
last_verified: 2026-08-21
status: active
requires: [dtc]
sequence_weight: 30
apply:
  route: "Open the plan at a participating financial institution once the DTC is approved"
  source: rdsp-canada-ca
third_party:
  who: "A financial institution that offers the RDSP"
  produces: "The registered plan itself"
  ask_for: "Ask directly whether the branch administers RDSPs. Not all do, and being told 'no' at one branch is not an answer about the program."
surface_when:
  - q_dtc_status: [approved]
claims: []
sources: [rdsp-canada-ca]
---

## What it is

A registered savings plan that carries the Canada Disability Savings Grant, which matches
contributions, and the Canada Disability Savings Bond, which pays into the plan for
low-income holders **without requiring any contribution at all**.

## Why it is in the sequence

The bond makes this worth opening even when there is no money to put in. That is the part
that gets missed: people read "savings plan", conclude it is for people with savings, and
close the page.

## Amounts

Grant and bond amounts, contribution limits, and the carry-forward rules are not yet
verified in this tool and are deliberately not stated here. See the CRA page below before
quoting a number to anyone.

## The third-party step

Not every financial institution offers the RDSP. The abandonment point here is a single
unhelpful branch visit. Ask whether the institution administers RDSPs before booking
anything.
