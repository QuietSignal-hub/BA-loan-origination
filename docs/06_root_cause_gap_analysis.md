# Root Cause and Gap Analysis

| Field | Value |
|---|---|
| Document ID | MCF-LO-06 |
| Version | 1.0 |
| Status | Reviewed with sponsor (simulated) |
| Owner | Jayesh, Business Analyst |
| Date | 2026-12-25 |
| Evidence | `data/processed/evidence/` (script `04_root_cause_evidence.py`), findings F-01 to F-12 in doc 05 |
| Diagrams | [`03_fishbone_lost_applicants.drawio`](../diagrams/03_fishbone_lost_applicants.drawio), [`04_fishbone_incomplete_files.drawio`](../diagrams/04_fishbone_incomplete_files.drawio) |

> **Summary.** Three problems account for most of the lost applicants and lost time:
>
> - **P1:** offers that are never returned, followed by a passive 30-day auto-cancel.
> - **P2:** files that come back incomplete, often more than once.
> - **P3:** online-form applicants who convert less than applicants whose application staff create.
>
> Eight root causes (RC-01 to RC-08) sit behind them. Each is backed by event-log evidence.
> The common thread is that **the process waits passively for the customer**. It sends offers by post, gives no
> clear document checklist, makes one call, and then lets the clock run out. The gap analysis turns each root
> cause into a desired state with a benchmark the process **already achieves** somewhere in 2016. That gives the
> to-be design (doc 07) realistic, evidence-based targets.

---

## 1. Problems selected for root cause analysis

Ranked by impact on the charter objectives (doc 01). All figures are from doc 05.

| ID | Problem | Size (2016) | Objectives hit |
|---|---|---|---|
| P1 | Offers never returned; applications auto-cancelled at 30 days | 9,594 offers never returned; 7,934 auto-cancellations (76.1% of all cancellations) | OBJ-01, OBJ-02 |
| P2 | Incomplete-document rework loops | 68.6% of validated files loop at least once; waiting for documents is 22.4% of accepted-loan time | OBJ-03, OBJ-04, OBJ-05 |
| P3 | Online-form applicants convert less | New credit: 49.5% accepted from the online form vs 60.9% when staff create the application (11.4 points) | OBJ-01 |

Not selected as a main problem: **staff workload and handoffs (H-04, partly supported)**. Meridian-owned time is
only 23.1% of an accepted loan's elapsed time, so it is a secondary lever (covered by RC-06).

## 2. Fishbone diagrams

### P1: Why applicants are lost after the offer

![Fishbone P1](img/03_fishbone_lost_applicants.png)

### P2: Why files come back incomplete

![Fishbone P2](img/04_fishbone_incomplete_files.png)

*Causes tagged "simulated" come from the simulated interviews (doc 04) and are opinions, not data. All other
causes are measured in the event log.*

## 3. Five Whys

### P1: Why are a third of applications cancelled?

| Why? | Answer | Evidence |
|---|---|---|
| 1. Why are applications cancelled? | Mostly because the customer never returns the offer | 9,362 of 10,431 cancellations (89.8%) happen with the offer sent but never returned |
| 2. Why is that a cancellation and not a late return? | The system cancels automatically 30 days after the last offer | 7,934 cancellations fall 29.5 to 31.5 days after the last offer; 99.7% are done by the system account |
| 3. Why does nobody act before day 30? | After one follow-up call around day 4 there is no further step: no reminder, no escalation, no re-offer | Median first follow-up at day 3.99; never-returned cases get 0.99 calls on average |
| 4. Why doesn't the one call help? | It is the same call for everyone, made at a fixed time, in list order, before most customers have even received the posted offer | Called vs not called by day 7: 58.9% vs 61.2% returned, i.e. no lift. Mailed offers take a median 7.19 days to come back |
| 5. Why does the offer take so long to come back? | The default channel posts a paper offer that must be signed and returned, though online return is already supported | 98.5% of first offers go by mail and online; online-only offers come back in 1.76 days vs 7.19, with the same acceptance |

**Root causes:** RC-01 (paper-first offer channel), RC-02 (passive 30-day auto-cancel), RC-03 (single, untargeted
follow-up).

### P2: Why do most files need rework?

| Why? | Answer | Evidence |
|---|---|---|
| 1. Why is validation slow? | Files loop back for missing documents, often several times | 68.6% of validated files have at least one loop; 26.0% have two or more |
| 2. Why are documents missing? | The customer does not know exactly what to send, and nobody checks before the signed offer comes back | Validation starts only after the offer is returned (`O_Returned` → `A_Validating`); no document checklist step exists in the log |
| 3. Why is the first loop not the last? | Missing items are chased by phone, and the system records only *that* a file is incomplete, not *what* is missing | 4.15 `W_Call incomplete files` sessions per affected case; no missing-document attribute in the log |
| 4. Why does it get worse over 2016? | No one measures first-time-complete, so the drift goes unnoticed | First-time-complete fell from 38.7% (March) to 27.8% (August) |
| 5. Why does it cost so much time? | Each loop waits on the customer, and the file is often picked up by a different validator who re-reads it | Median 1.01 days per loop for documents to come back; median 6 staff per case |

**Root causes:** RC-04 (no up-front checklist or pre-check), RC-05 (phone-based chasing, no upload, no
missing-item record), RC-06 (fragmented ownership), RC-08 (no measurement).

### P3: Why do online-form applicants convert less?

| Why? | Answer | Evidence |
|---|---|---|
| 1. Why do online applicants convert less? | More of them are cancelled (37.2% vs 28.2%, New credit) | `evidence/h06_origin.csv` |
| 2. Why are more cancelled? | Fewer return the offer (65.4% vs 74.4%) | same |
| 3. Why do fewer return it? | They have had no conversation with Meridian when the offer arrives, and it arrives later | First offer after a median 1.34 days for online applicants vs 0.01 days when staff create the application (the offer is made during the contact) |
| 4. Why is there no conversation? | Online leads go into a work queue and are completed later; the first human contact is the follow-up call after the offer | `W_Handle leads` and `W_Complete application` follow `A_Submitted`; `A_Concept` → `A_Accepted` median wait 20.7 hours |
| 5. Why does this matter? | Without an early conversation the offer is not tailored, and the customer is left to act alone | Applications with 2+ offers (tailored) are accepted 59.3% vs 53.2% (association) |

**Root cause:** RC-07 (no early human or guided contact for online applicants).

## 4. Root cause register

| ID | Root cause | Category | Problem | Evidence (doc 05 finding) | Confidence |
|---|---|---|---|---|---|
| RC-01 | Offers go out paper-first (mail and online), needing a signed paper return, although online return is supported | Process / Technology | P1 | F-05: 98.5% of first offers mailed; 5.4 days slower return; same acceptance | High |
| RC-02 | Fixed 30-day auto-cancel with no reminder, escalation or re-offer step | Policy / System | P1 | F-02, F-03: 7,934 auto-cancellations; 32.4% of offers still out at day 14 would still return | High |
| RC-03 | One follow-up call around day 4, the same for every customer, not prioritised by risk | Process / People | P1 | F-04: no measurable lift from the call | Medium (observational) |
| RC-04 | No document checklist given or pre-check done before the signed offer is returned | Process | P2 | F-06: 68.6% of validated files loop; trend worsening | High |
| RC-05 | Missing documents chased by phone; no upload channel; missing items not recorded | Technology / Data | P2 | F-06, F-07: 4.15 call sessions per affected case; no attribute for missing items | High |
| RC-06 | Case ownership fragmented across many staff; queue load not matched to staffing | People | P2, H-04 | F-09: median 6 staff per case; internal decision time rises in busy weeks (Spearman 0.58) | Medium (association) |
| RC-07 | Online applicants get no early guided or human contact before the offer | Process / Customer | P3 | F-10: 11.4-point conversion gap (New credit) | Medium (selection effects possible) |
| RC-08 | Key process data not captured: offer age alerts, missing-document reasons, document arrival time, contact outcomes, cancellation reason | Measurement | P1, P2 | F-07: attributes absent from the log | High |

## 5. Hypotheses that the data rejected or narrowed

Reporting what is **not** true matters as much as what is, because it stops money going to the wrong fix.

| Hypothesis | What the sponsor believed | What the data shows | Consequence for the to-be |
|---|---|---|---|
| H-02 (part) | Mailed offers convert worse | Same first-offer acceptance (43.0% vs 42.7%). The problem is **speed**, not persuasion | Fix the channel for speed; do not redesign the offer content |
| H-03 | Slow follow-up loses customers | Follow-up timing barely varies and the call shows no lift. The loss is the **silence after the call** until the 30-day cancel | Replace the single call with a timed reminder sequence and a targeted call before day 30; do not just "call sooner" |
| H-04 (part) | Validators are understaffed; that is why it is slow | Internal time is only 23.1% of accepted-loan cycle time; customer wait is 76.9% | Staffing is a secondary lever; hiring alone would not fix cycle time |

## 6. Gap analysis

Desired states use **benchmarks already achieved in 2016** (best month, best segment or best variant, from
`kpi/kpi_baseline.csv`, `kpi/kpi_by_segment.csv` and `mining/variants_top25.csv`). Final targets are confirmed in
the benefits case (doc 12).

| ID | Area | As-is (2016) | Desired state | Benchmark already achieved | Gap | Root cause | Objective |
|---|---|---|---|---|---|---|---|
| GAP-01 | Offer channel | 98.5% of first offers posted; median 7.19 days to return | Online offer with e-signature by default; post only on request | Online-only offers: median 1.76 days to return, same acceptance | ~5.4 days per offer; channel default | RC-01 | OBJ-02, OBJ-04 |
| GAP-02 | Unreturned offers | 7,934 silent auto-cancellations at day 30 | Reminder sequence (e.g. day 3, 7, 14) and a targeted call before cancellation; customer can extend | 32.4% of offers still out at day 14 are returned anyway; 16.0% at day 21 | No action between first call and day 30 | RC-02, RC-03 | OBJ-01, OBJ-02 |
| GAP-03 | Follow-up targeting | Same call for all, ~day 4, no lift | Calls prioritised by drop-out risk and offer age | n/a (new capability) | No risk-based work queue | RC-03, RC-08 | OBJ-01 |
| GAP-04 | Document completeness | First-time-complete 31.40% | Document checklist tailored to application type, given at offer; pre-check before validation | Best month 38.71% (March); Limit raise 52.65% | 7.3 points to best month; 21.3 to limit-raise level | RC-04 | OBJ-03 |
| GAP-05 | Missing-document handling | Chased by phone; 4.15 call sessions per affected case; missing items not recorded | Customer portal upload; missing-item list recorded and shown to customer and contact center | n/a (new capability) | No upload, no structured reason codes | RC-05, RC-08 | OBJ-03, OBJ-05 |
| GAP-06 | Cycle time | Accepted loans: median 14.82 days; all closed: 19.07 | Most accepted loans follow the clean path | Best variants (one offer, no loop): 10.6 to 11.6 days; best month for all closed 16.91 | 3 to 4 days per accepted loan | RC-01, RC-04, RC-05 | OBJ-04 |
| GAP-07 | Case ownership | Median 6 staff, 5 handoffs per case | One named owner per case through validation; workload-based queue | Accepted loans with no loop and 1 to 4 staff: 9.08 days vs 14.46 with 9+ | Fragmented ownership | RC-06 | OBJ-04, OBJ-05 |
| GAP-08 | Online applicant journey | Online New credit conversion 49.5% | Guided completion and a fast first offer for online applicants (e.g. instant offer or call-back on submit) | Staff-created New credit: 60.9% | 11.4 points | RC-07 | OBJ-01 |
| GAP-09 | Process data | No document arrival time, missing-item reason, contact outcome or cancellation reason | Captured as structured fields; KPIs on dashboard | n/a | Data not captured | RC-08 | All |

## 7. From gaps to requirements (preview of Phase 3)

| Gap | Candidate change (to be costed in doc 07) | Likely requirement area (BRD, doc 08) |
|---|---|---|
| GAP-01 | E-signature online offer as default channel | Offer management, e-signature integration, compliance disclosures |
| GAP-02, GAP-03 | Automated reminder sequence; configurable cancel window; risk-ranked follow-up queue | Workflow rules, notifications, consent, work queue |
| GAP-04, GAP-05 | Document checklist by application type; upload portal; missing-item reason codes | Customer portal, document management, data capture |
| GAP-06, GAP-07 | Case ownership rule; workload-balanced assignment | Work allocation, reporting |
| GAP-08 | Guided online completion and fast first offer | Online application, decisioning |
| GAP-09 | New data fields and a KPI dashboard | Data requirements, MI reporting (Power BI) |
