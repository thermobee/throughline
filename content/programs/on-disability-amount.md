---
id: on-disability-amount
name: Ontario disability amount
short_name: ON disability amount
type: program
jurisdiction: ontario
authority: Canada Revenue Agency, administering Ontario tax
delivers: [tax-reduction]
gateway: false
last_verified: 2026-08-21
status: active
requires: [dtc, file-tax-return]
sequence_weight: 30
apply:
  route: "Claimed on the Ontario portion of the tax return"
  source: dtc-canada-ca
third_party:
  who: "None"
  produces: "Nothing"
  ask_for: "Nothing. This one follows the federal approval."
surface_when:
  - q_dtc_status: [approved]
    q_ontario: ["yes"]
claims: []
sources: [dtc-canada-ca]
---

## What it is

Ontario's provincial disability amount, which the province harmonises with the federal
DTC. One federal approval, two credits.

## Why it is listed separately

Because it is the clearest illustration of the gateway: an approval granted by the CRA
under a federal test changes what Ontario collects, with no second application and no
second medical form. People assume provincial money requires a provincial process. Here
it does not.

## Amounts

Not yet verified in this tool.
