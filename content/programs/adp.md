---
id: adp
name: Assistive Devices Program
short_name: ADP
type: program
jurisdiction: ontario
authority: Ministry of Health
delivers: [device-funding]
gateway: false
last_verified: 2026-08-21
status: active
requires: []
sequence_weight: 35
apply:
  route: "Assessment by an ADP-authorised assessor, who submits the application"
  source: adp-ontario-ca
third_party:
  who: "An ADP-authorised assessor, and a vendor registered with the program"
  produces: "The authorising assessment and the device quote"
  ask_for: >-
    Ask whether the assessor is ADP-authorised for the specific device category before the
    appointment. Authorisation is per category, and an assessment by the wrong person does
    not convert into a funded device.
surface_when:
  - q_ontario: ["yes"]
    q_device_need: ["yes"]
    q_has_health_card: ["yes"]
claims:
  - id: adp-share
    label: Share of approved device cost generally funded
    value: "Up to 75%"
    kind: amount
    effective: "2026-08-21"
    volatile: ad-hoc
    source: adp-ontario-ca
    verified: "2026-08-21"
  - id: adp-duration
    label: Minimum expected duration of need
    value: "Six months or longer"
    kind: rule
    effective: "2026-08-21"
    volatile: ad-hoc
    source: adp-ontario-ca
    verified: "2026-08-21"
sources: [adp-ontario-ca]
---

## What it is

Funding toward equipment and supplies: generally up to 75% of the approved cost of a
device. Requires an Ontario health card and a need expected to last six months or more.

## Say the limit first

**It will not fund a device needed only for work, school, or recreation.** A person told
to "apply to ADP" for a device they need for a job will spend weeks getting to that answer.
Better to learn it in the first minute.

The other limit is the funded share. Up to 75% means a co-payment remains, and for
expensive equipment that remainder is itself a barrier. ODSP recipients should check the
ODSP health and disability benefits before assuming the balance is unaffordable.

## The third-party step

This one is gated on the assessor, not on you. Assessor authorisation is granted per device
category. Confirm the category before the appointment.
