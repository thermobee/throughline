# Source materials

Everything consulted while building this, and what each thing was used for.

Two categories: the **specification** this was built from, and the **external sources**
the content cites. They are held to different standards. The specification is taken as
given. External sources are verified, dated, and re-checked on a cadence.

Last reviewed: 2026-08-21.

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
| All provinces except Alberta pledged no clawback against the CDB | s5.1 | CBC, 2025-06-20 |
| ODSP single-person maximum $1,408/month | s5.2 | ontario.ca, as of July 2025 |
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
| `cdb-canada-ca` | [Canada Disability Benefit](https://www.canada.ca/en/services/benefits/disability/canada-disability-benefit.html) | CDB amounts, thresholds, age range, back-pay window | weekly |
| `canada-gazette-ii-cdb` | [Canada Gazette Part II](https://gazette.gc.ca/rp-pr/publications-eng.html) | CDB regulation amendments, the $150 supplement | daily |
| `finance-release-2026-05-29` | [Finance Canada news](https://www.canada.ca/en/department-finance/news.html) | 2026 DTC indexed amounts | fortnightly |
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
| `odsp-directives-ontario-ca` | [ODSP policy directives](https://www.ontario.ca/document/ontario-disability-support-program-policy-directives-income-support) | Operative rules; changes here precede the public pages | daily |
| `drug-coverage-ontario-ca` | [Get coverage for prescription drugs](https://www.ontario.ca/page/get-coverage-prescription-drugs) | ODB automatic coverage, including at 65+ | weekly |
| `tdp-ontario-ca` | [Trillium Drug Program](https://www.ontario.ca/page/get-help-high-prescription-drug-costs) | Deductible, program year, September 30 deadline | weekly |
| `adp-ontario-ca` | [Assistive Devices Program](https://www.ontario.ca/page/assistive-devices-program) | Funded share, duration rule, exclusions | fortnightly |

### Tier 3 — journalistic

| id | Source | Used for | Status |
|---|---|---|---|
| `cbc-clawback-2025-06-20` | CBC News, 2025-06-20 | The clawback pledge by all provinces except Alberta | Unresolved, see below |

---

## 3. Unresolved

Recorded rather than papered over.

1. **`cbc-clawback-2025-06-20` has no permalink and does not fetch.** The build doc cites
   "CBC, 2025-06-20" without a URL. The registry points at `cbc.ca/news`, which timed out
   during the 2026-08-21 pipeline run. This matters more than its tier suggests: the
   clawback fact is load-bearing content, used on the CDB page and in a check, because
   fear of a clawback is a named reason Ontarians decline to apply.
   **Wanted:** a government confirmation, provincial or federal, to cite instead of the
   news report.

2. **`finance-release-2026-05-29` points at the news index, not the release.** The build
   doc names the date but not the URL. The 2026 DTC figures currently rest on that
   undated index page.
   **Wanted:** the permalink for that release.

3. **`canada-gazette-ii-cdb` points at the publications index.** Same shape of problem, for
   the 2026-07-01 issue carrying the $150 supplement.
   **Wanted:** the deep link to the registered regulation.

4. **The ODSP single-person maximum is from July 2025 and is now withheld on the site.**
   416 days unverified at build time. The figure is in the content with provenance; the
   site refuses to quote it. See `DECISIONS.md` D12.
   **Wanted:** the current amount from `odsp-ontario-ca`, plus a bumped `verified` date.

5. **PDF-only sources named in the build doc s9 are not yet in the registry.** The TDP
   guide and the ISAC health benefits guide are called out as the actual engineering work
   for tier 2. Nothing here parses PDFs yet.

---

## 4. How this list is kept true

- `content/sources.yaml` is the single registry. Nothing is cited from anywhere else.
- `throughline urls` confirms every URL still resolves.
- `throughline fresh` fetches on each source's cadence, diffs against the last snapshot,
  ranks figure changes above prose changes, and names the claims that depend on the
  changed page.
- Nothing in that pipeline can edit content. A source change becomes a content change
  only through a human commit. See `DECISIONS.md` D26 and D27.
