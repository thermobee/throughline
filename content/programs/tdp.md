---
id: tdp
name: Trillium Drug Program
short_name: TDP
type: program
jurisdiction: ontario
authority: Ministry of Health
delivers: [drug-coverage]
gateway: false
last_verified: 2026-08-21
status: active
requires: []
excluded_by: [odsp]
sequence_weight: 12
apply:
  route: "Household application to the Trillium Drug Program"
  source: tdp-ontario-ca
third_party:
  who: "Usually none. A pharmacy will often help complete the form."
  produces: "Nothing clinical"
  ask_for: "Ask a pharmacist to help with the form. They do this routinely and it costs nothing."
timeline:
  note: "Program year runs August 1 to July 31. Apply by September 30 to be reimbursed for the previous program year."
surface_when:
  - q_ontario: ["yes"]
    q_odsp_status: [never, applied-waiting, denied, unsure]
    q_drug_costs: [high, unsure]
claims:
  - id: tdp-deductible
    label: Annual deductible
    value: "Approximately 4% of after-tax household income"
    kind: amount
    effective: "2026-08-01"
    volatile: annual
    next_adjustment: "2027-08-01"
    source: tdp-ontario-ca
    verified: "2026-08-21"
  - id: tdp-program-year
    label: Program year
    value: "August 1 to July 31"
    kind: rule
    effective: "2026-08-01"
    volatile: annual
    next_adjustment: "2027-08-01"
    source: tdp-ontario-ca
    verified: "2026-08-21"
  - id: tdp-deadline
    label: Deadline to be reimbursed for the previous program year
    value: "September 30"
    kind: deadline
    effective: "2026-08-01"
    volatile: annual
    next_adjustment: "2027-08-01"
    source: tdp-ontario-ca
    verified: "2026-08-21"
sources: [tdp-ontario-ca, drug-coverage-ontario-ca]
---

## What it is

Drug cost coverage for people who are **not** on social assistance and whose prescription
costs are high relative to their income. The deductible is roughly 4% of after-tax
household income; above that, the program pays.

## Why this is the most commonly missed program in this entire tool

It does not require a disability. It has no medical form and no adjudication. And it is
exactly the program that fits the person whose ODSP application is sitting in a
months-long medical determination with drug costs accruing the whole time.

Nobody routes people here, because it sits under Health rather than Social Services, and
because the person who needs it is in the middle of a different application.

## The deadline that costs people money

The program year runs August 1 to July 31. **Apply by September 30 to be reimbursed for the
previous program year.** Miss that date and the prior year is gone, even if every receipt
was kept.

## Who should stop reading

If you already receive ODSP or Ontario Works, you have the
[Ontario Drug Benefit](/programs/odb/) automatically and this program is not for you.
