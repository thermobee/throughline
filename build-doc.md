# Throughline — v1 Scope Document

**Scope:** Federal + Ontario. Single life event: disability.
**Delivery:** Intermediary-first, then consumer. See section 3.
**Status:** Draft. Content only; no design or UI decisions in this document.
**Facts as of:** 2026-08-21. Every figure below carries a source and a date because the entire premise of this product is that these numbers go stale.

### On the name

**Throughline** — the product is the connecting thread across a seam neither government can cross: the DTC on one side, ODSP on the other, and the sequence running through both. Names the thesis rather than the category, and survives the addition of other life events later.

Alternatives considered: *Stepwise* (utilitarian, reads as software rather than mission — suits an intermediary-first launch, slightly clinical); *Keystone* (accurate metaphor, crowded name); *Next Right Thing* (warmest, closest to the positioning, carries a recovery-community echo that may read as apt or off-key).

Constraints held regardless of final choice:

- **Nothing implying government affiliation.** No "Canada," "Ontario," "Service," "Official"; no maple leaf or trillium. This is a legal and trust problem, not an aesthetic one — a user who believes they are on a government site and receives bad guidance is a materially worse outcome than one who knows the tool is independent.
- **No "disability" in the name.** The seniors and newcomer chains are planned; the content architecture already supports them.
- **No "benefits" in the name.** Benefits Wayfinder and benefitcheck.ca occupy that space; using it starts a comparison on their terms.

`throughline.ca` availability not yet verified.

---

## 1. The problem

The gap between what people are entitled to and what they receive is not primarily a knowledge gap about programs. It breaks into three distinct failures, and they need different solutions:

**Failure A — Non-filing.** Roughly 10–12% of Canadians don't file a tax return, and working-age non-filers were estimated to have lost $1.7B in cash benefits in 2015 (Robson & Schwartz, *Canadian Public Policy*). Nearly all CRA-delivered benefits require a filed return.

**Failure B — Unknown eligibility.** People who do file, and who would qualify, never apply because they don't know a program exists or assume they don't qualify.

**Failure C — Process attrition.** People who know about a program and start it, but abandon it midway — usually at a step requiring a third party (a doctor, a form, an assessment).

**This product targets B and C only.** A navigates people who are not in the system at all; a website does not reach them. Ottawa is already moving on A: Budget 2025's automatic federal benefits framework (Bill C-31), with a deemed-filing pilot expected Fall 2026, targeting 3,000 non-filers for the 2025 tax year and scaling to 50,000 by 2027 (PBO, June 2026).

Note that this federal automation covers **federal benefits only**. The provincial layer is untouched by it. That is where the durable opportunity sits.

---

## 2. Why disability, and why Ontario

**Why disability:** it has a gateway structure. One approval — the Disability Tax Credit — unlocks a chain of downstream programs. That means a single successful navigation has outsized value, and it gives the tool a clear primary goal rather than a diffuse "here are 40 programs" list.

**Why Ontario:** ~39% of the national population, one provincial ruleset, English-only for v1.

**Explicitly not Quebec for v1.** Quebec administers its own income tax, its own pension plan, and its own parental insurance, and carries French-language obligations. Adding it is closer to building a second product than extending this one. Revisit only after the Ontario model is proven.

---

## 3. Delivery model — decided

**Intermediary-first, then consumer. Same content model, same freshness pipeline, two front ends, shipped roughly a year apart.**

The primary users at launch are the people who already do this work: community legal clinic staff, CVITP tax clinic volunteers, hospital and community-health social workers, disability-organisation caseworkers.

**Why this order, and it isn't audience size:**

**Only the intermediary version produces a correction signal.** A caseworker who sees the tool get ODSP's prescribed-class route wrong will report it, because they know the domain and will hit the error weekly. A consumer who receives bad guidance leaves silently and the error persists. For a product whose central risk is quietly-wrong content, that feedback loop is worth more than reach. A few dozen people in Ontario will debug the content for free because it makes their jobs easier.

**It lowers the accuracy bar to something achievable.** Direct-to-consumer requires a person in a difficult situation to decide whether to trust an unknown website. Intermediary means someone they already trust is holding the tool and can catch an error before it reaches anyone. The standard moves from "must be right" to "must be right or visibly uncertain" — the second is buildable now, the first is not.

**Not both at once.** Two front ends means two interfaces — dense and citation-first for the caseworker, guided and plain-language for the consumer — built simultaneously with no feedback loop to inform either. The consumer version is better for having been de-risked first.

**What would change this decision:** discovering that intermediaries already have adequate internal tooling, or that clinic-side adoption means a long procurement and training slog. Both are cheap to check — a couple of conversations with a Kitchener-area legal clinic settles it, and research can't answer it.

---

## 4. The core inefficiency this exploits

**There are two separate disability determinations in Ontario, they use different tests, they are run by different governments, and they do not talk to each other.**

| | Disability Tax Credit (DTC) | ODSP |
|---|---|---|
| Authority | CRA (federal) | Ministry of Children, Community and Social Services (Ontario) |
| Test | Severe and prolonged impairment; markedly restricted in a basic activity of daily living, or life-sustaining therapy | Substantial impairment expected to last a year or more, causing substantial restriction in ability to work, care for self, or take part in community life |
| Certified by | Medical practitioner, Form T2201 | Approved health care professional |
| Delivers | Tax reduction + gateway status | Monthly income support + health benefits |

A person approved for one is frequently eligible for the other and does not know it. ODSP receipt does not affect DTC eligibility — they must be applied for separately. **The single highest-value thing this tool can do is detect that someone holds one and not the other.**

Secondary high-value detection: **DTC retroactivity.** The DTC can be requested for up to 10 prior tax years via T1-ADJ or CRA My Account, which the CRA will reassess. Most people approved for the DTC do not know this and claim forward only.

---

## 5. Program map — v1 content scope

### 5.1 The federal gateway chain

**Disability Tax Credit (DTC)** — the root node. Non-refundable credit; 2026 base amount $10,341, a federal credit of $1,448 at the 14% rate. Under-18 supplement of $6,032 in 2026. Application is Form T2201; as of the CRA's current guidance, applications must go via the digital DTC application form or by mail — *not* through the "submit documents" section of a CRA account. Versions of T2201 printed before 2023 are not accepted as of 2026-09-08.
*Source: canada.ca DTC page; Dept. of Finance news release 2026-05-29.*

DTC approval unlocks:

- **Canada Disability Benefit (CDB)** — monthly payment for ages 18–64. Established by the Canada Disability Benefit Act (in force 2024-06-22); regulations in force 2025-05-15. First eligibility month June 2025, first payments July 2025. Maximum $200/month at launch; indexed. Back payments available up to 24 months from application, but not for months before June 2025. Income-tested — Service Canada's published thresholds are $23,000 adjusted family net income for a single person and $32,500 for a couple. A one-time $150 supplement takes legal effect 2026-09-01, paid automatically to CDB recipients to offset the cost of obtaining DTC certification.
  *Source: canada.ca CDB program page (updated 2026-08-19); Canada Gazette Part II, 2026-07-01.*
- **Registered Disability Savings Plan (RDSP)**, with the Canada Disability Savings Grant and Canada Disability Savings Bond.
- **Child Disability Benefit** (for under-18 dependants).
- **Canada Workers Benefit disability supplement.**
- **Ontario's provincial disability amount**, which Ontario harmonises with the federal DTC.

**Critical fact for the tool to surface prominently:** all provinces and territories except Alberta pledged not to claw back their own disability benefits against the CDB. Fear of clawback against ODSP is a live reason Ontarians decline to apply, and it is unfounded here.
*Source: CBC, 2025-06-20.*

### 5.2 The Ontario layer

- **ODSP** — income support plus health, dental, vision, and assistive-device coverage. Single-person maximum for basic needs and shelter was $1,408/month as of July 2025. Application is a single online intake shared with Ontario Works, followed by a **separate medical determination that can take months**. Note the "prescribed class" route, which bypasses disability adjudication entirely — a high-value, low-awareness path.
- **Ontario Drug Benefit (ODB)** — automatic for ODSP and OW recipients, and for all Ontarians 65+.
- **Trillium Drug Program (TDP)** — for people *not* on social assistance with high drug costs relative to income. Deductible is approximately 4% of after-tax household income. **Does not require a disability.** Program year runs August 1 to July 31; apply by September 30 to be reimbursed for the previous program year. This is the most commonly missed program for people who are disabled but not on ODSP.
- **Assistive Devices Program (ADP)** — generally pays up to 75% of approved device costs. Requires an Ontario health card and a need lasting six months or more. Will not fund devices solely for work, school, or recreation.
- **Extended Health Benefit / Transitional Health Benefit** — for people leaving ODSP due to income. Both are exit-path programs, and people leaving ODSP for work are a population that reliably falls through gaps.

---

## 6. What the tool does

**Primary output: a personalised, ordered sequence of actions — not a list of programs.**

The ordering matters more than the content. The chain has hard dependencies:

1. File a tax return (gates almost everything)
2. Apply for the DTC (gates the CDB, RDSP, CDB-child, CWB supplement)
3. Apply for the CDB (requires DTC approval already in hand)
4. Apply retroactively for prior DTC years (only makes sense post-approval)

A user told to "apply for the Canada Disability Benefit" without being told the DTC comes first will fail. Most existing government content presents these as a flat list.

**Second output: the third-party step, made explicit.** Every abandonment point in this chain is a step requiring someone else — a medical practitioner completing T2201, an ADP assessor, an approved health professional for ODSP. The tool should name who is needed, what they must produce, and what to ask for. This is the C-failure intervention and it is where a navigator beats a search engine.

**Third output: the "you may already qualify for the other one" check.** Per section 4.

---

## 7. What the tool must not do

- **Not determine eligibility.** It surfaces likely-relevant programs and the path to applying. It does not tell anyone they qualify.
- **Not give tax or legal advice.**
- **Not state a dollar figure without a date and a source.** Every amount in this domain is indexed or annually revised.
- **Not be the system of record.** Always link out to the authoritative page.

---

## 8. Positioning against the government sites

**Plain language is not the differentiator.** Canada.ca has invested years and real money in plain-language rewriting and the result is decent. "Government writing is confusing so we will write it better" is a weak thesis that weakens further each year, and it is the pitch behind most failed civic-tech projects. Do not build on it.

The defensible angles are the ones government structurally cannot occupy:

**1. The join.** Canada.ca cannot publish about ODSP. Ontario.ca cannot publish about the DTC. Neither owns the other's content and neither can accept liability for its accuracy — no amount of budget changes that. The entire premise in section 4 lives in the seam between two publishers. This is a jurisdictional advantage rather than a content-quality one, which is what makes it durable.

**2. Sequence over inventory.** Government sites are organised by the department that owns the program. This one is organised by what has to happen first. "Apply for the CDB" and "apply for the DTC" appear as peer items on federal pages when one is a hard prerequisite for the other.

**3. Negative and discouraging information.** The largest angle. A government page will never say *your first DTC application will likely be denied and you should plan to appeal* — yet many successful claims are approved on second review, particularly for mental health and cumulative impairments. It will not say *ODSP's medical determination takes months, so start it now and apply to TDP in the meantime.* It will never say *don't bother with this one.* Departments cannot publish content that discourages applications or forecasts their own failure rates.

**4. Naming the fear, not just the fact.** Canada.ca states neutrally that the CDB supplements provincial programs. It does not say: *you are afraid ODSP will claw this back, and in Ontario it will not.* The fear is the barrier; government communications address facts.

**5. The third-party script.** What to actually say to a doctor to get T2201 completed properly. Government will not write this — it reads as coaching an applicant.

**Concede outright:** authority, currency, completeness, and free operation. Do not compete on any of them. Link out on every claim and position the tool as what gets people *to* the government pages in the right order and prepared.

**One-line version:** canada.ca answers questions; this tells people which question to ask next.

---

## 9. Content architecture

**Two source tiers with different handling:**

*Tier 1 — canada.ca.* Single domain, consistent structure, predictable URLs. Straightforward to crawl and diff.

*Tier 2 — Ontario.* Scattered across ontario.ca, ServiceOntario, the Ontario Drug Benefit forms site, and ministry policy directives. No shared schema. Some content is PDF-only (the TDP guide, ISAC's health benefits guide). This heterogeneity is the actual engineering work.

**Freshness — the load-bearing requirement.** Content in this domain has predictable change cadences, and the checker should be tuned to them rather than run uniformly:

| Trigger | Cadence |
|---|---|
| Indexed dollar amounts (DTC base, CDB max, thresholds) | Annually, January and July |
| TDP program year rollover | August 1 |
| Federal budget / economic update | Ad hoc, watch for announcements |
| Canada Gazette Part II for CDB regulation amendments | Continuous |
| Form version deprecations (e.g. pre-2023 T2201) | Ad hoc, high impact |

A stale figure here is worse than no figure. Consider showing a "last verified" date on every quantitative claim, visible to the user.

---

## 10. Technical architecture

**The stack is deliberately unexciting.** The difficulty in this product is content accuracy and freshness, not engineering. Every hour spent on infrastructure is an hour not spent verifying that the ODSP prescribed-class route is described correctly.

### 10.1 Content lives in git, not a database or CMS

This is the most consequential decision in the build, and it is not a default-to-simple argument. Git provides, at no cost, exactly what this product needs: diffs when a government page changes, a real `last_verified` history per program, blame on every individual claim, and a pull-request workflow for corrections.

Section 3's bet is that caseworkers will report errors. If a correction is a PR or an issue against a specific file, that loop closes tightly. If it is an email that someone retypes into Postgres, it does not close at all.

### 10.2 Content model

One file per program. Structured frontmatter carrying explicit dependency edges (`requires: [dtc]`), a `last_verified` date, and a source URL per quantitative claim. Prose body for the human-readable guidance.

The ordering logic in section 6 is then a topological sort over real data — deterministic, testable, and inspectable — rather than something a model re-derives on each request.

**Resist the vector store as source of truth.** This domain has hard dependencies and requires legal precision; semantic chunking discards exactly that. Retrieval over chunks is a later addition for free-text search, not the foundation.

**No hardcoded figures anywhere in application code.** Every amount and threshold in section 5 is versioned content with a last-verified field from the first commit. These numbers are what the freshness pipeline exists to re-check.

### 10.3 The pipeline is the actual product

Fetch, diff against last-known state, flag changed pages for human review. **Never auto-publish.** Scheduled on the cadences in section 9.

Python, because that is where the parsing libraries are and there are PDF-only sources to handle (the TDP guide, the ISAC health benefits guide).

### 10.4 Front end

Static site generator over the content files. Astro if the option of islands later has value; Hugo or Eleventy if not. The caseworker interface is dense, citation-heavy, and effectively read-only — it needs neither a client-side framework nor a runtime.

### 10.5 Hosting — split deliberately

**Pipeline in the homelab. Public site on a CDN.**

The reflex to run the whole thing on the existing self-hosted Kubernetes stack should be resisted for the public-facing half. A static artifact serving disabled Ontarians in a crisis should not depend on a residential uplink, an ISP, or a maintenance window. The split also keeps the site trivially cheap to keep alive if the pipeline goes untended — which matters for a civic tool people may come to depend on.

---

## 11. Accuracy posture

The failure mode that kills this product is confidently telling someone they qualify for something they don't, or missing something they do. Proposed stance:

- Retrieval must be grounded and quote-linked to a specific government page — no free generation of eligibility rules.
- Where the source is ambiguous, say so and link out rather than resolving it.
- Log every case where the model declined to answer; that log is the roadmap for content gaps.

---

## 12. Open questions

1. **Does the "you have one but not the other" check work without account linking?** It may be answerable from a short self-report questionnaire, which avoids handling any personal data at all.
2. **Is there an existing navigator to check first?** Benefits Wayfinder and several disability-specific non-profits operate in this space. Same discipline as before: verify before assuming the gap is open.
3. **Bilingual obligation.** English-only for v1 is defensible for Ontario but worth naming as a deliberate deferral, not an oversight.

---

## 13. Explicitly out of scope for v1

- Quebec, and all provinces other than Ontario
- Life events other than disability (seniors, newcomers, families, caregivers)
- Any attempt to address non-filing (Failure A)
- Automated form submission or filing on a user's behalf
- French-language content