# Source materials

Everything consulted while building this, and what each thing was used for.

Two categories: the **specification** this was built from, and the **external sources**
the content cites. They are held to different standards. The specification is taken as
given. External sources are verified, dated, and re-checked on a cadence.

Last reviewed: 2026-08-21. Registry corrected under `DECISIONS-ON-OPEN-QUESTIONS.md` D7, D8, D9, D12.

---

## 1. Specification

| Material | Role |
|---|---|
| `build-doc.md` (in this repository) | The only specification. Every program, figure, sequencing rule, positioning argument, and architectural decision implemented here traces to a section of it. Cited throughout the code as `build-doc.md sN`. |

Facts taken from the build doc rather than from a primary source, with the doc's own
attribution preserved:

| Fact | Build doc section | Attribution given there |
|---|---|---|
| 10–12% of Canadians do not file; $1.7B in lost benefits, 2015 | s1 | Robson & Schwartz, *Canadian Public Policy* |
| Deemed-filing pilot, Fall 2026, 3,000 → 50,000 non-filers | s1 | PBO, June 2026 |
| Bill C-31, automatic federal benefits framework | s1 | Budget 2025 |
| DTC 2026 amounts: $10,341 base, $1,448 credit at 14%, $6,032 under-18 supplement | s5.1 | canada.ca DTC page; Dept. of Finance news release 2026-05-29 |
| Pre-2023 T2201 printings rejected as of 2026-09-08 | s5.1 | canada.ca DTC page |
| CDB: Act in force 2024-06-22, regulations 2025-05-15, first eligibility June 2025, first payments July 2025, $200/month max, 24-month back pay, $23,000 / $32,500 thresholds | s5.1 | canada.ca CDB page (updated 2026-08-19) |
| CDB one-time $150 certification supplement, effective 2026-09-01 | s5.1 | Canada Gazette Part II, 2026-07-01 |
| ~~All provinces except Alberta pledged no clawback against the CDB~~ | s5.1 | **Withdrawn.** Inaccurate and wrongly scoped for an Ontario tool. Replaced with the Ontario-specific fact below. |
| Ontario exempts the CDB as income, so it is not deducted from ODSP | — | CBC, 2025-05-28, permalink verified and text confirmed |
| ~~ODSP single-person maximum $1,408/month~~ | s5.2 | **Superseded.** Now $1,436/month ($825 basic needs + up to $611 shelter), effective 2026-07-01, confirmed directly on ontario.ca 2026-08-21 |
| TDP deductible ≈4% of after-tax household income; program year Aug 1–Jul 31; Sept 30 deadline | s5.2 | ontario.ca |
| ADP funds up to 75% of approved cost; six-month duration; not for work/school/recreation only | s5.2 | ontario.ca |
| ODSP and DTC test wordings | s4 | CRA and MCCSS |

Nothing in this repository asserts a figure that is not in the table above or in the
registry below. Where the build doc gives no figure, the content says so and links out
rather than filling the gap. See `DECISIONS.md` D13.

---

## 2. External sources cited by the content

The machine-readable registry is `content/sources.yaml`, which is what the freshness
pipeline reads. This section is the human-readable version of the same list.

Every URL below returned HTTP 200 on 2026-08-21, checked with `throughline urls`, and
was fetched and snapshotted by `throughline fresh --all` on the same date.

### Tier 1 — canada.ca (uniform structure, predictable URLs)

| id | Page | Used for | Re-checked |
|---|---|---|---|
| `dtc-canada-ca` | [Disability tax credit](https://www.canada.ca/en/revenue-agency/services/tax/individuals/segments/tax-credits-deductions-persons-disabilities/disability-tax-credit.html) | DTC eligibility, application route, 10-year retroactivity, Ontario harmonisation | weekly |
| `t2201-canada-ca` | [Form T2201](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/t2201.html) | Form version deprecation, certification step | fortnightly |
| `cdb-canada-ca` | [Canada Disability Benefit](https://www.canada.ca/en/services/benefits/disability/canada-disability-benefit.html) | Age range, back-pay window. **Carries no dollar figures.** | weekly |
| `cdb-amount-canada-ca` | [CDB — How much you could receive](https://www.canada.ca/en/services/benefits/disability/canada-disability-benefit/amount.html) | The maximum and both income thresholds | weekly |
| `esdc-cdb-programme` | [CDB programme page (ESDC)](https://www.canada.ca/en/employment-social-development/programs/disability-benefit.html) | The $150 certification supplement and its regulatory basis | daily |
| `finance-release-2026-05-29` | [Secretary of State Long highlights actions on the DTC](https://www.canada.ca/en/department-finance/news/2026/05/secretary-of-state-long-highlights-actions-to-make-it-easier-to-access-the-disability-tax-credit.html) | 2026 DTC indexed amounts | fortnightly |
| `rdsp-canada-ca` | [RDSP](https://www.canada.ca/en/revenue-agency/services/tax/individuals/topics/registered-disability-savings-plan-rdsp.html) | Grant and bond, DTC prerequisite | weekly |
| `cdb-child-canada-ca` | [Child disability benefit](https://www.canada.ca/en/revenue-agency/services/child-family-benefits/child-disability-benefit.html) | Automatic payment with the CCB | weekly |
| `cwb-canada-ca` | [Canada Workers Benefit](https://www.canada.ca/en/revenue-agency/services/child-family-benefits/canada-workers-benefit.html) | Disability supplement | weekly |
| `t1adj-canada-ca` | [Form T1-ADJ](https://www.canada.ca/en/revenue-agency/services/forms-publications/forms/t1-adj.html) | Retroactive DTC adjustment route | fortnightly |

### Tier 2 — Ontario (scattered across sites, no shared schema)

| id | Page | Used for | Re-checked |
|---|---|---|---|
| `odsp-ontario-ca` | [ODSP](https://www.ontario.ca/page/ontario-disability-support-program) | Program description, amounts, intake | weekly |
| `odsp-eligibility-ontario-ca` | [ODSP eligibility for income support](https://www.ontario.ca/page/ontario-disability-support-program-eligibility-income-support) | The prescribed-class route (term confirmed present on page, 2026-08-21) | fortnightly |
| `odsp-ddp-ontario-ca` | [Disability Determination Package](https://www.ontario.ca/page/ontario-disability-support-program-disability-determination-package) | The third-party medical step | fortnightly |
| `odsp-health-benefits-ontario-ca` | [ODSP health and disability benefits](https://www.ontario.ca/page/ontario-disability-support-program-health-and-disability-benefits) | Extended and Transitional Health Benefit (both terms confirmed on page) | fortnightly |
| `odsp-working-ontario-ca` | [Working and earning on ODSP](https://www.ontario.ca/page/working-and-earning-ontario-disability-support-program) | The exit path | fortnightly |
| `odsp-basic-needs-directive` | [Directive 6.1 — Basic needs calculation](https://www.ontario.ca/document/ontario-disability-support-program-policy-directives-income-support/61-basic-needs) | Basic needs component | weekly |
| `odsp-shelter-directive` | [Directive 6.2 — Shelter calculation](https://www.ontario.ca/document/ontario-disability-support-program-policy-directives-income-support/62-shelter-calculation) | Shelter maximum and the actual-cost cap | weekly |
| `odsp-directives-ontario-ca` | [ODSP policy directives](https://www.ontario.ca/document/ontario-disability-support-program-policy-directives-income-support) | Operative rules; changes here precede the public pages | daily |
| `drug-coverage-ontario-ca` | [Get coverage for prescription drugs](https://www.ontario.ca/page/get-coverage-prescription-drugs) | ODB automatic coverage, including at 65+ | weekly |
| `tdp-ontario-ca` | [Trillium Drug Program](https://www.ontario.ca/page/get-help-high-prescription-drug-costs) | Deductible, program year, September 30 deadline | weekly |
| `adp-ontario-ca` | [Assistive Devices Program](https://www.ontario.ca/page/assistive-devices-program) | Funded share, duration rule, exclusions | fortnightly |

### Tier 3 — journalistic

| id | Source | Used for | Status |
|---|---|---|---|
| `cbc-ontario-no-clawback-2025-05-28` | [CBC, "Ontario won't claw back federal disability benefit"](https://www.cbc.ca/news/canada/ottawa/ontario-won-t-claw-back-federal-disability-benefit-1.7538517) | Ontario exempts the CDB as income | Permalink verified, article text confirmed |
| `cbc-cdb-applications-2025` | [CBC, CDB applications open](https://www.cbc.ca/news/politics/canada-disability-benefit-program-applications-1.7567191) | CDB application timing | Permalink verified |

---

## 3. Resolved on 2026-08-21

- **The 2026 DTC amounts** now cite a Finance Canada permalink instead of the news index.
- **The $150 CDB supplement** now cites the ESDC programme page instead of the Gazette index.
- **The clawback fact** was both re-sourced and corrected: the national claim was withdrawn
  as inaccurate, and the Ontario-specific fact replaces it, cited to a verified permalink
  whose text was confirmed to say what is claimed.
- **The ODSP maximum** was re-verified directly against ontario.ca and updated to
  $1,436/month, with its components and the shelter cap now stated.

## 4. Unresolved

Recorded rather than papered over.

1. **Three PDF sources still have no verified permalink.** The extraction capability is
   built and round-trip tested, so these can be registered the moment the URLs are known.
   Nothing is registered on a guess.
   - **ISAC OW/ODSP/OCB rates sheet.** Now the preferred freshness target for ODSP rates,
     because it is versioned, dated and annual, where the ontario.ca page is none of those.
     `incomesecurity.org/policy-advocacy/ow-odsp-ocb-rates/` returns 404; the ODSP category
     page resolves but is a listing, which the permalink rule rejects.
   - **Trillium Drug Program guide.** The deductible mechanics live in it. The ontario.ca
     TDP page links to no PDF.
   - **ISAC Guide to Health Benefits in Ontario.** Covers the EHB/THB exit paths.

2. **Disability Without Poverty's CDB clawback tracker could not be registered.**
   `disabilitywithoutpoverty.ca` returns HTTP 400 to the pipeline's client, with and
   without a browser user-agent. A maintained tracker would be a better freshness target
   than a dated news article for a fact that drives a check.
   **Wanted:** a fetchable URL, or a decision to fetch it with a different client.

3. **Both journalistic sources remain journalistic.** The Ontario clawback fact is
   load-bearing and rests on a news report.
   **Wanted:** a provincial or federal confirmation to cite alongside it.

4. **The 2026 DTC under-18 supplement of $6,032 has no confirmed source.** The Finance
   release carries the $10,341 base and the $1,448 credit but not this figure, and neither
   the canada.ca DTC page nor the T2201 page states any amount at all. The claim is marked
   `support: unconfirmed` and withheld from the site.
   **Wanted:** the page that states it.

5. **Two figures were found stale or misattributed by the pipeline's claim check**, and are
   recorded here as a caution rather than an open item: the CDB maximum was $200 in content
   when the current figure is $204.20, and the ODSP components were attributed to a summary
   page that does not carry them. Both are corrected. The lesson is that an adjustment date
   taken from the calendar rather than from the source is a guess.

6. **The federal CDB amount page contradicts itself, and no annual figure is safe to
   quote.** As of 2026-08-22 it states the current monthly maximum of $204.20 for July 2026
   to June 2027, while its calculation formula and all worked examples still subtract from
   the superseded annual base of $2,400 (the July 2025 to June 2026 figure). Three candidate
   annual figures are therefore in circulation and none is citable: $2,400 (stated, but
   superseded), $2,450.40 (the current monthly times twelve, stated nowhere), and $2,450.00
   (carried by the Benefits Wayfinder, matching neither).
   **Action taken:** the monthly maximum is asserted; no annual figure is. This is the
   `claim-vs-source` discipline working as intended — a figure that cannot be pointed at
   does not get published.

7. **Prosper Canada's Benefits Wayfinder and Disability Benefits Compass** were read during
   the D1 evaluation and are cited in `COMPASS-EVALUATION.md`. They are not in the registry
   because nothing in the content depends on them. If Throughline continues, they become
   competitive context rather than sources.

---

## 4. How this list is kept true

- `content/sources.yaml` is the single registry. Nothing is cited from anywhere else.
- `throughline urls` confirms every URL still resolves.
- `throughline fresh` fetches on each source's cadence, diffs against the last snapshot,
  ranks figure changes above prose changes, and names the claims that depend on the
  changed page.
- Nothing in that pipeline can edit content. A source change becomes a content change
  only through a human commit. See `DECISIONS.md` D26 and D27.
