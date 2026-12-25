# To-Be Process Design and Solution Options

| Field | Value |
|---|---|
| Document ID | MCF-LO-07 |
| Version | 1.0 |
| Status | Option B approved by sponsor (simulated) |
| Owner | Jayesh, Business Analyst |
| Date | 2026-12-25 |
| Inputs | Root causes RC-01 to RC-08 and gaps GAP-01 to GAP-09 (doc 06); costs from `scripts/05_benefits_model.py` → `data/processed/options/` |
| Diagram | [`diagrams/05_to_be_bpmn.drawio`](../diagrams/05_to_be_bpmn.drawio) |

> **Summary.** The to-be process stops waiting passively for the customer. It has seven changes (TB-01 to TB-07):
>
> - a digital offer with e-signature by default;
> - a document checklist, upload portal and automated completeness check;
> - a reminder sequence and risk-ranked follow-up before the 30-day cancellation;
> - one named case owner;
> - a same-day call-back for online applicants;
> - a missing-items list the customer can see;
> - the data needed to manage all of this.
>
> Three options were costed. **Option B, the digital offer and document hub, is recommended.** Its first release is
> Option A's configuration quick wins, live in about 1.4 months. Option B scores **4.0 of 5** against 3.8 for A and
> 2.7 for C. Base-case cost is **€679,560 one-time** and **€204,106 a year** to run, so **€1.29 million over three
> years**.
>
> ⚠️ All costs are built from **cost inputs simulated for portfolio purposes** (`docs/assumptions.md`, A-20 to A-32).
> Volumes that drive run cost (offers, reminders, staff) are real, from the 2016 event log. Benefits, ROI and
> payback are calculated in the benefits case (doc 12).

---

## 1. Design principles

Each principle answers a root cause from doc 06.

| Principle | Root cause addressed |
|---|---|
| **Digital by default, paper on request.** The offer is signed and returned online. | RC-01 |
| **Act before the clock runs out.** Every unreturned offer gets a planned sequence of nudges before cancellation. | RC-02, RC-03 |
| **Right first time.** The customer knows exactly what to send, and the system checks it before a person does. | RC-04, RC-05 |
| **One owner per case.** Fewer handoffs, less re-reading. | RC-06 |
| **Same-day human contact for online applicants.** | RC-07 |
| **Measure what matters.** Capture the data the 2016 log lacked. | RC-08 |
| **Keep the controls.** Credit, fraud and compliance checks are unchanged; speed comes from removing waits, not checks. | INT-04, INT-07 (simulated) |

## 2. To-be process

![To-be BPMN](img/to_be_bpmn.png)

*Preview rendered from the draw.io source; green = new or changed step.*

### 2.1 Change register

| ID | Change | Who is affected | Gap / root cause | KPIs moved | Benchmark already achieved in 2016 |
|---|---|---|---|---|---|
| TB-01 | **Digital offer with e-signature by default**; post only on request | Customer, Loan Officer, system | GAP-01 / RC-01 | KPI-03, KPI-06 | Online-only offers return in a median 1.76 days vs 7.19 by mail, with the same first-offer acceptance (42.7% vs 43.0%) |
| TB-02 | **Document checklist** by application type and loan goal, given at application and with the offer; **upload portal**; **automated completeness pre-check** before a validator opens the file | Customer, Validator, system | GAP-04, GAP-05 / RC-04, RC-05 | KPI-05, KPI-06, KPI-08 | First-time-complete 31.40% today; best month 38.71%; limit-raise applications 52.65% |
| TB-03 | **Reminder sequence** on days 3, 7 and 14 (e-mail, or SMS where the customer consented); **risk-ranked follow-up call** from day 7; **pre-cancel notice** on day 25 with a one-time extension on request | Customer, Loan Officer, system | GAP-02, GAP-03 / RC-02, RC-03 | KPI-01, KPI-02, KPI-03 | 12,230 applications still had the offer out at day 14, and 32.4% of those still returned it; at day 21, 16.0% |
| TB-04 | **One named case owner** from completion to decision; workload-based allocation | Loan Officer, Validator | GAP-07 / RC-06 | KPI-06, KPI-08 | Accepted loans with no loop: 9.08 days with 1 to 4 staff vs 14.46 with 9 or more |
| TB-05 | **Online fast-track**: a same-day call-back task for every online submission; guided completion | Loan Officer, customer | GAP-08 / RC-07 | KPI-01, KPI-07 | New credit: 60.9% accepted when staff create the application vs 49.5% from the online form |
| TB-06 | **Missing-items list with reason codes**, sent to the customer and visible to the contact center | Validator, customer, contact center | GAP-05 / RC-05, RC-08 | KPI-05, KPI-08 | Replaces an average of 4.15 phone-chasing sessions per affected case |
| TB-07 | **Data and MI**: document-received time, missing-item codes, contact attempts and outcomes, cancellation reason; KPI dashboard and offer-age alerts | Data/BI, managers | GAP-09 / RC-08 | All (measurement) | n/a |

### 2.2 As-is vs to-be by step

| Step | As-is (2016) | To-be |
|---|---|---|
| Apply | Online form, no document guidance | Guided online form with a checklist of documents for this application type (TB-02) |
| Complete application | Online leads wait in a queue; `A_Concept` → `A_Accepted` median 20.7 hours | Same-day call-back for online submissions (TB-05) |
| Send offer | Mail and online for 98.5% of first offers | Digital offer with e-signature link; post on request (TB-01) |
| Customer returns offer | Median 7.83 days; 9,594 never returned | E-sign and upload in the portal; reminders on days 3/7/14 (TB-01, TB-03) |
| Follow-up | One call around day 4, no measurable lift | Risk-ranked call from day 7 for offers not yet returned (TB-03) |
| Cancellation | Silent auto-cancel at day 30 (7,934 cases) | Pre-cancel notice on day 25; one extension on request; cancellation reason captured (TB-03, TB-07) |
| Completeness | 68.6% of validated files loop; chased by phone | Automated pre-check; missing-items list in the portal (TB-02, TB-06) |
| Validation | Median 6 staff per case | One named case owner (TB-04) |
| Decision | Unchanged credit and fraud rules | Unchanged |

## 3. Solution options

Three options were assessed. Costs are from `data/processed/options/option_costs.csv`. The range is the low and
high scenario of the simulated cost inputs.

### Option A: Process and configuration quick wins

Configuration of the current loan origination system and workflow engine, plus content and scripts. No new
integrations.

- **Covers:** TB-01 partly (online default, no e-signature: the customer accepts online as online-only customers do
  today); TB-02 partly (checklist by e-mail, no portal or pre-check); TB-03 partly (e-mail reminders, call queue
  sorted by offer age); TB-07 partly (cancellation-reason and missing-item picklists).
- **Does not cover:** e-signature, document upload, automated pre-check, SMS, risk-ranked queue, case ownership,
  online fast-track.

| | Value |
|---|---|
| Effort | 120 person-days, 2.0 sprints |
| Elapsed time | 1.4 months (base) |
| One-time cost | €113,580 base (€81,540 to €157,020) |
| Annual run cost | €7,800 base |
| 3-year cost | €136,980 base (€90,540 to €202,920) |

| Pros | Cons |
|---|---|
| Fast, cheap, low risk; uses capability that already exists (online-only offers) | Leaves the document loop largely as is (no upload, no pre-check) |
| No vendor procurement | Phone chasing continues; no structured missing-item data for the contact center |
| Proves the reminder and channel changes before investing | E-mail-only reminders; no risk targeting |

### Option B: Digital offer and document hub (recommended)

Option A's configuration as Release 1, then targeted builds on the current system: e-signature integration,
customer portal with document upload and missing-items list, automated completeness pre-check, reminder engine with
consent check and SMS, risk-ranked follow-up queue, case-owner allocation, online fast-track task, new data fields
and a KPI dashboard.

- **Covers:** TB-01 to TB-07 in full.

| | Value |
|---|---|
| Effort | 820 person-days, 13.7 sprints (one scrum team) |
| Elapsed time | 7.8 months (base, including 1.5 months for e-signature vendor selection); quick wins live in month 2 |
| One-time cost | €679,560 base (€482,080 to €954,940) |
| Annual run cost | €204,106 base: support €106,600, e-signature €59,470, portal hosting €35,000, SMS €3,036 |
| 3-year cost | €1,291,878 base (€820,193 to €1,981,779) |

| Pros | Cons |
|---|---|
| Closes all nine gaps, including the document loop | Higher cost; e-signature fee grows with volume |
| Builds on the current system: no migration, controls unchanged | Needs vendor selection (e-signature) and a privacy review of the portal |
| Phased: Release 1 delivers Option A's quick wins first | One scrum team is fully committed for about seven months |

### Option C: Replace with a SaaS digital lending platform

Replace the loan origination system with an off-the-shelf digital lending platform (e-signature, portal, automated
workflow and decisioning included).

| | Value |
|---|---|
| Effort | 1,600 person-days (two teams, vendor and internal) |
| Elapsed time | 12.1 months (base, including 6 months procurement and onboarding) |
| One-time cost | €1,407,840 base (€1,004,320 to €1,963,360) |
| Annual run cost | €504,000 base: subscription €400,000, support €104,000 |
| 3-year cost | €2,919,840 base (€1,874,320 to €4,375,360) |

| Pros | Cons |
|---|---|
| Modern platform with capability beyond this problem | Two to three times the cost of B; no benefit for about a year |
| Vendor carries the product roadmap | Data migration and re-validation of every credit, fraud and compliance control |
| | Solves problems the data did not show; risk of scope creep |

## 4. Evaluation

Scores are the BA's judgment (1 = poor, 5 = strong), with the rationale recorded in
`data/assumptions/option_scores.csv`; totals are calculated in `data/processed/options/option_scoring.csv`.

| Criterion | Weight | A | B | C | Rationale |
|---|---|---|---|---|---|
| Value: gaps closed (GAP-01 to GAP-09) | 35% | 2 | 5 | 5 | A closes parts of five gaps by configuration; B and C close all nine |
| 3-year cost | 20% | 5 | 3 | 1 | €136,980 / €1,291,878 / €2,919,840 (base) |
| Time to first value | 15% | 5 | 4 | 1 | B's Release 1 is Option A; C delivers nothing for about 12 months |
| Delivery risk | 15% | 5 | 3 | 1 | Configuration vs targeted build vs platform replacement |
| Regulatory and control fit | 15% | 4 | 4 | 3 | A and B keep current controls; C must re-validate them |
| **Weighted total (out of 5)** | 100% | **3.8** | **4.0** | **2.7** | |

**Sensitivity of the decision:** A and B are close (3.8 vs 4.0). The choice depends on how much **value** the
builds add beyond the quick wins, especially the document loop (TB-02, TB-06), which Option A does not touch.
That is quantified in the benefits case (doc 12). The recommendation is therefore staged with a gate (below).

## 5. Recommendation

**Adopt Option B, delivered in three releases, with a go / no-go gate after Release 1.**

| Release | Scope | Indicative timing | Gate |
|---|---|---|---|
| R1: Quick wins (= Option A) | Online offer default, e-mail reminders on days 3/7/14, pre-cancel notice, checklist e-mail, call queue by offer age, cancellation-reason and missing-item picklists | Sprints 1–2 (weeks 1–4) | Measure KPI-02, KPI-03 and offer return time for 6–8 weeks against the baseline |
| R2: Digital offer and follow-up | E-signature, SMS with consent, risk-ranked follow-up queue, online same-day call-back | Sprints 3–5 (weeks 5–10) | Benefits case confirms value of R3 |
| R3: Document hub and ownership | Portal upload with checklist and missing-items list, automated pre-check, case owner allocation, KPI dashboard and alerts | Sprints 6–10, hardening sprint 11 (weeks 11–22) | UAT sign-off |

The detailed sprint plan with story points is in doc 09: 11 sprints, against 13.7 sprints of effort and 7.8 months elapsed
in the cost estimate. The difference is contingency for e-signature vendor onboarding, which runs in parallel with R1.
The R1 gate has 6 weeks of live data (weeks 5–10) before R3 starts in week 11. Requirements are in the BRD (doc 08).

## 6. Value levers to quantify in the benefits case (doc 12)

These are the volumes each change acts on, all from the 2016 log. Doc 12 will apply conservative improvement rates
based on achieved benchmarks.

| Lever | Volume it acts on (2016) | Change |
|---|---|---|
| Recover unreturned offers | 9,594 offers never returned; 12,230 applications still out at day 14 | TB-01, TB-03 |
| Faster offer return | 7.19 vs 1.76 median days to return (mail vs online-only) | TB-01 |
| Fewer incomplete loops | 15,003 cases with a loop; 62,256 incomplete-file call sessions; 3,835 hours of incomplete-file calls | TB-02, TB-06 |
| Online conversion gap | 20,423 online applications; 49.5% vs 60.9% accepted (New credit) | TB-05 |
| Shorter cycle time | Accepted loans 14.82 days median vs 10.6 to 11.6 on the clean path | TB-01, TB-02, TB-04 |

## 7. Decision record (simulated)

| Date | Decision | By |
|---|---|---|
| 2026-12-22 | Option B approved in principle; Release 1 funded; R2/R3 funding subject to gate review and benefits case | Head of Consumer Lending (SH-01), simulated |
| 2026-12-22 | Product Owner to confirm the 30-day auto-cancel configuration (A-14) and the reminder capability of the workflow engine | IT / Product Owner (SH-06), simulated |
| 2026-12-22 | Compliance to review consent basis for SMS and the e-signature approach | Compliance (SH-07), simulated |
