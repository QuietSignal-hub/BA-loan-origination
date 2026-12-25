# As-Is Process Analysis and KPI Baseline

| Field | Value |
|---|---|
| Document ID | MCF-LO-05 |
| Version | 1.0 |
| Status | Reviewed with sponsor (simulated) |
| Owner | Jayesh, Business Analyst |
| Date | 2026-12-25 |
| Evidence | `scripts/02_process_mining.py`, `03_kpi_baseline.py`, `04_root_cause_evidence.py` → `data/processed/{mining,kpi,evidence}/` |
| Diagram | [`diagrams/02_as_is_bpmn.drawio`](../diagrams/02_as_is_bpmn.drawio) |

> **Summary.** The process is slow because it **waits on the customer**, not because staff are slow. Staff work
> about **45 minutes** on an average application, but a closed case takes a median **19.1 days**: work is
> **0.14%** of the elapsed time. For accepted loans, **76.9%** of the elapsed time is spent waiting for the customer:
> first to return the signed offer (**54.5%**), then to send missing documents (**22.4%**).
>
> Applicants are lost at one point above all: **9,594 applications (30.6% of those sent an offer) never return
> it**. The system then cancels them automatically **30 days** after the last offer: **7,934 cancellations, 76.1%
> of all cancellations**. Before that, the customer gets one follow-up call around day 4, and our analysis shows
> that call has no measurable effect.
>
> Of the six hypotheses, **two are supported** (incomplete-file loops drive cycle time; online-form applicants
> convert less), **three are partly supported** (mailed offers are slower but not less accepted; workload and
> handoffs add internal wait; multiple offers go with higher conversion), and **one is rejected as stated**
> (follow-up *timing* is not what loses customers; the passive 30-day wait is).

---

## 1. Scope, data and method

| Item | Detail |
|---|---|
| Data | BPI Challenge 2017 event log: 1,202,267 events, 31,509 applications (filed 2016), 42,995 offers, events to 1 Feb 2017 |
| Closed cases | 31,411 reach an end state (`A_Pending`, `A_Denied`, `A_Cancelled`); 98 open at extract are excluded from rates (A-02) |
| Process map and variants | `A_` (application) and `O_` (offer) states; `W_` work items are analysed separately because they make almost every case unique |
| Work vs wait | Staff work sessions rebuilt from `W_` lifecycle events: a session runs from `start`/`resume` to the next `suspend`/`complete`/`ate_abort`. 254,370 sessions. The system account `User_1` is excluded (A-03). Sessions are capped at 8 hours (A-11); only 0.092% exceed it |
| Tools | Python, pandas, pm4py (directly-follows graph, performance DFG) |

**How to read time figures:** "median" is used because durations are heavily skewed; P90 shows the long tail.

## 2. Discovered process

![As-is BPMN](img/as_is_bpmn.png)

*Preview rendered from the draw.io source. Numbers on the diagram are read from the script outputs.*

The most frequent hand-overs between states (pm4py directly-follows graph, `mining/dfg_edges.csv`):

| From → To | Times | Median wait | What it means |
|---|---|---|---|
| `A_Concept` → `A_Accepted` | 31,509 | 20.7 hours | Application waits for a Loan Officer to complete it |
| `A_Complete` → `A_Validating` | 18,541 | 170.4 hours (7.1 days) | Offer is out; waiting for the customer to return it |
| `A_Complete` → `A_Cancelled` | 8,034 | 736.5 hours (30.7 days) | Offer never returned; auto-cancelled |
| `O_Returned` → `A_Incomplete` | 14,054 | 25.9 hours | File judged incomplete after return |
| `A_Incomplete` → `A_Validating` | 14,333 | 23.3 hours | Customer sends missing documents; file re-validated |
| `A_Validating` → `O_Accepted` | 7,144 | 6.0 hours | Clean file approved |

## 3. Variant analysis

There are **2,630 distinct variants** (paths through application and offer states). The top 10 cover **56.7%** of
cases; 1,835 variants occur only once (5.8% of cases). Source: `mining/variants_top25.csv`, `variant_summary.csv`.

| Rank | Variant (short) | Cases | Share | Cum. | Median days | Outcome |
|---|---|---|---|---|---|---|
| 1 | Online → 1 offer → **no return → auto-cancel** | 5,094 | 16.2% | 16.2% | 31.8 | Cancelled |
| 2 | Online → 1 offer → returned → 1 incomplete loop → accepted | 1,974 | 6.3% | 22.4% | 13.6 | Accepted |
| 3 | Staff-created → 1 offer → returned → **clean** → accepted | 1,913 | 6.1% | 28.5% | 10.6 | Accepted |
| 4 | Staff-created → 1 offer → no return → auto-cancel | 1,887 | 6.0% | 34.5% | 30.8 | Cancelled |
| 5 | Online → 1 offer → returned → **clean** → accepted | 1,778 | 5.6% | 40.1% | 11.6 | Accepted |
| 6 | Staff-created → 1 offer → 1 incomplete loop → accepted | 1,424 | 4.5% | 44.7% | 12.9 | Accepted |
| 7 | Online → 1 offer → returned → denied | 1,277 | 4.1% | 48.7% | 13.1 | Denied |
| 8 | Online → 1 offer → incomplete, accepted without re-validation event | 1,252 | 4.0% | 52.7% | 16.6 | Accepted |
| 9 | Online → 2 offers → no return → auto-cancel | 638 | 2.0% | 54.7% | 32.0 | Cancelled |
| 10 | Staff-created → 1 offer → incomplete, accepted without re-validation event | 636 | 2.0% | 56.7% | 14.8 | Accepted |

**Best-performing variants (benchmark for to-be targets):** variants 3 and 5, a single offer returned and approved
with no incomplete loop, finish in a median **10.6 to 11.6 days**, against 14.8 days for all accepted loans.

## 4. Conversion funnel and drop-off points

![Funnel](img/funnel.png)

| Stage | Cases | % of created | Lost from previous |
|---|---|---|---|
| Application created | 31,509 | 100.0% | |
| Offer created | 31,509 | 100.0% | 0 |
| Offer sent to customer | 31,362 | 99.5% | 147 |
| Offer returned by customer | 21,768 | 69.1% | **9,594** |
| Accepted loan (`A_Pending`) | 17,228 | 54.7% | 4,540 (mostly denied: 3,752) |

**Where cancelled applications are lost** (`mining/dropoff_cancelled_by_stage.csv`):

| Stage at cancellation | Cases | % of cancelled |
|---|---|---|
| Offer sent, never returned | 9,362 | 89.8% |
| Waiting for missing documents | 876 | 8.4% |
| Before an offer was sent | 110 | 1.1% |
| In validation after return | 83 | 0.8% |

**Denials** (3,752 cases) happen late: 94.2% after the customer returned the offer, and 36.1% after at least one
incomplete-document loop, so both the customer and staff have already invested effort.

## 5. Throughput and waiting time

| Segment | Cases | Median days | P90 days |
|---|---|---|---|
| Created → first offer sent | 31,362 | 0.93 | 3.58 |
| First offer sent → first offer returned | 21,768 | 7.83 | 18.57 |
| First return → decision (accepted loans) | 17,228 | 4.91 | 15.99 |
| `A_Incomplete` → next `A_Validating` (documents back) | 16,939 | 1.01 | 6.99 |
| **Created → decision, all closed cases (KPI-06)** | 31,411 | **19.07** | **34.99** |
| Created → `A_Pending` | 17,228 | 14.82 | 32.87 |
| Created → `A_Denied` | 3,752 | 14.09 | 29.53 |
| Created → `A_Cancelled` | 10,431 | 31.61 | 38.61 |
| Last offer sent → `A_Cancelled` | 10,321 | 30.67 | 30.91 |

Source: `mining/step_times_days.csv`.

**Where an accepted loan's time goes** (`evidence/cycle_time_decomposition.csv`):

![Cycle time decomposition](img/cycle_decomposition.png)

| Segment | Owner | % of total cycle time | Median days per case |
|---|---|---|---|
| A. Created → first offer sent (completion and offer) | Meridian | 7.8% | 0.86 |
| B. Offer sent → offer returned (customer decides and signs) | Customer | 54.5% | 7.79 |
| C. Waiting for missing documents (incomplete loop) | Customer | 22.4% | 0.97 |
| D. Validation and decision, excluding C | Meridian | 15.3% | 2.10 |

**Work vs. wait.** Staff recorded 23,695 hours of work sessions in total, 45.1 minutes per closed case on average.
Against a 19-day median cycle, **work is 0.14% of elapsed time** (KPI-09). Even allowing for work done outside the
system (calls not logged as sessions, A-12), the process is dominated by waiting.

## 6. Rework loops

| Loops per validated file | Cases | % of validated |
|---|---|---|
| 0 (first time complete) | 6,867 | 31.4% |
| 1 | 9,317 | 42.6% |
| 2 | 3,970 | 18.2% |
| 3 | 1,234 | 5.6% |
| 4 or more | 482 | 2.2% |

![Loops vs cycle time](img/loops_cycle_time.png)

Other repeated work (`mining/rework.csv`):

- `A_Validating` occurs more than once in 11,669 cases (37.0% of all applications).
- `W_Call incomplete files` averages **4.15 staff sessions per case** where it occurs (62,256 sessions in total).
- `W_Validate application` averages **3.33 staff sessions per case**.
- 8,559 applications (27.2%) get more than one offer.

**The trend is worsening.** The first-time-complete rate fell from **38.7%** for applications started in March to
**27.8%** in August, and stayed near 29% through November (`kpi/kpi_by_month.csv`).

![First-time-complete trend](img/ftc_trend.png)

## 7. Staff work, handoffs and roles

**Where staff time goes** (`mining/work_by_item.csv`):

| Work item | Lane | Staff sessions | Cases | Sessions per case | Total hours | % of staff work |
|---|---|---|---|---|---|---|
| W_Validate application | Validator | 72,932 | 21,870 | 3.33 | 8,942 | 37.7% |
| W_Complete application | Loan Officer | 52,321 | 29,646 | 1.76 | 5,379 | 22.7% |
| W_Call after offers | Loan Officer | 60,560 | 31,362 | 1.93 | 4,646 | 19.6% |
| W_Call incomplete files | Validator | 62,256 | 15,003 | 4.15 | 3,835 | 16.2% |
| W_Assess potential fraud | Fraud | 1,320 | 301 | 4.39 | 652 | 2.8% |
| W_Handle leads | Loan Officer | 4,891 | 3,643 | 1.34 | 235 | 1.0% |

Incomplete-file work (`W_Call incomplete files`) plus re-validation is a large share of back-office effort that a
first-time-complete file would avoid.

**Handoffs** (`mining/handoff_summary.csv`): a closed case is touched by a median **6 staff** (mean 6.23), with a
median **5 handoffs** between people (P90: 11). Most handoffs stay within a lane (Validator to Validator 83,672;
Loan Officer to Loan Officer 56,238); the planned cross-lane handoff is Loan Officer to Validator (21,663).

**Roles (tests assumption A-09)** (`mining/role_overlap.csv`, `staff_primary_lane.csv`): of 148 staff, 114
(77.0%) did both Loan Officer and Validator work at some point. Still, most specialise: 79 of the 95 staff whose
main lane is Loan Officer spend at least 70% of their time there, as do 45 of the 50 primary Validators and all 3
fraud specialists. The swim lanes are therefore **functional roles**, not separate teams.

## 8. KPI baseline

Source: `kpi/kpi_baseline.csv`. "Best month" is the best full month of 2016 (December excluded as it has a shorter
follow-up window). It shows what the current process has already achieved and anchors realistic targets.

| ID | KPI | Baseline 2016 | Best month | Best month value |
|---|---|---|---|---|
| KPI-01 | Conversion rate (closed cases → `A_Pending`) | **54.85%** | Jun | 57.45% |
| KPI-02 | Cancellation rate | **33.21%** | Jun | 31.39% |
| KPI-03 | Offer return rate (cases) | **69.41%** | May | 71.13% |
| KPI-04 | Offer acceptance rate (offers sent → `O_Accepted`) | **41.28%** | Aug | 43.74% |
| KPI-05 | First-time-complete rate | **31.40%** | Mar | 38.71% |
| KPI-06 | Cycle time, median / P90 (days) | **19.07 / 34.99** | May / Mar | 16.91 / 32.70 |
| KPI-07 | Time to first offer, median (days) | **0.93** | Mar | 0.61 |
| KPI-08 | Touches per case, median (staff work sessions) | **7** | Aug | 6 |
| KPI-09 | Work share of cycle time | **0.14%** | May | 0.18% |
| — | Cases with an incomplete loop | 47.61% | Mar | 41.48% |
| — | Cycle time, accepted loans, median (days) | 14.82 | Jan | 13.10 |
| — | Staff work minutes per closed case, mean | 45.13 | Aug | 35.71 |
| — | Denial rate (context) | 11.94% | | |

**By segment** (`kpi/kpi_by_segment.csv`): Limit-raise applications convert at 73.37% and are first-time complete
52.65% of the time, against 52.61% and 28.29% for New credit. Staff-created applications convert at 64.70% against
49.48% for the online form (see H-06 for the like-for-like comparison).

## 9. Hypothesis results

Source: `evidence/hypothesis_summary.csv` and the `evidence/h0x_*.csv` tables.

| ID | Hypothesis | Verdict | Key evidence |
|---|---|---|---|
| H-01 | Incomplete-file loops drive cycle time | ✅ **Supported** | Accepted loans: median 11.14 days with no loop, 14.58 with one, 25.41 with three or more. Waiting for documents is 22.4% of all accepted-loan time and 59.4% of the validation phase in one-loop cases. Staff work rises from 40.2 to 52.8 minutes per case with one loop |
| H-02 | Mailed offers convert worse or slower | 🟡 **Partly supported**: slower yes, worse no | Mailed offers take a median 7.19 days to come back vs 1.76 for online-only (like-for-like by type and amount: 7.43 vs 1.74). First-offer acceptance is the same (43.0% vs 42.7%); like-for-like acceptance favours online-only (45.9% vs 41.3%). 98.5% of first offers go by mail and online |
| H-03 | Customers not followed up promptly drop out | ❌ **Rejected as stated** | Follow-up timing barely varies (median first call day 3.99) and does not change outcomes: of offers still out at day 7, 58.9% are returned if called vs 61.2% if not. Never-returned cases got 0.99 calls on average. The loss comes from what happens next: nothing until the 30-day auto-cancel (7,934 cases, 99.7% done by the system account) |
| H-04 | Workload and handoffs add waiting time | 🟡 **Partly supported** | In weeks with more returned offers, the internal decision time on clean files is longer (Spearman 0.58 across 44 weeks; median 1.73 days). Accepted loans with no loop take 9.08 days with 1–4 staff vs 14.46 days with 9+ (Spearman 0.37). Association only, and internal time is just 23.1% of accepted-loan cycle time (segments A + D) |
| H-05 | Multiple offers improve conversion | 🟡 **Partly supported** | 2+ offers: 59.3% accepted, 30.0% cancelled; 1 offer: 53.2% and 34.4%. But cycle time is longer (24.05 vs 17.40 days), and engaged customers are more likely to ask for alternatives (reverse causality) |
| H-06 | Online-form and staff-created applications differ | ✅ **Supported** | New credit only: 49.5% accepted and 37.2% cancelled from the online form vs 60.9% and 28.2% when staff create the application. Staff-created cases get their first offer almost immediately (median 0.01 days vs 1.34) |

![Offer return curve](img/return_curve.png)

![Cancellation timing](img/cancel_timing.png)

![Channel comparison](img/channel.png)

![Origin comparison](img/origin.png)

## 10. Findings register

| ID | Finding | Evidence | Hypothesis |
|---|---|---|---|
| F-01 | 9,594 applications (30.6% of those sent an offer) never return the offer; this is the largest single loss point | Funnel | H-03 |
| F-02 | The system auto-cancels 30 days after the last offer: 7,934 cancellations (76.1%), 99.7% by the system account | `h03_cancel_timing.csv` | H-03 |
| F-03 | Offers still out at day 14 are returned 32.4% of the time, at day 21 16.0%: there is a recoverable window before day 30 | `h03_return_curve.csv` | H-03 |
| F-04 | One follow-up call around day 4, then nothing; the call shows no measurable lift | `h03_followup_landmark.csv` | H-03 |
| F-05 | Mailed offers come back 5.4 days slower (median) than online-only offers, with no loss in acceptance; 98.5% of first offers are mailed | `h02_*` | H-02 |
| F-06 | 68.6% of validated files need at least one incomplete-document loop; each loop adds days; the trend worsened during 2016 | `h01_*`, `kpi_by_month.csv` | H-01 |
| F-07 | The log does not record *which* documents are missing, nor when documents arrive (validation starts the moment the file is opened) | `profile/attributes.csv` | data gap |
| F-08 | 76.9% of an accepted loan's elapsed time is customer wait; staff work is 0.14% of elapsed time | `cycle_time_decomposition.csv` | H-01, H-04 |
| F-09 | Internal decision time grows in busy weeks, and cases with more staff take longer | `h04_*` | H-04 |
| F-10 | Online-form applicants convert 11.4 points lower than staff-created ones (New credit) | `h06_origin.csv` | H-06 |
| F-11 | Applications with 2+ offers convert better but take longer | `h05_offers.csv` | H-05 |
| F-12 | Denials come late: 94.2% after the customer returned the offer | `denied_profile.csv` | — |

## 11. Limitations

- **Correlation, not causation.** Like-for-like comparisons reduce, but do not remove, selection effects (for example,
  who is chosen for an online-only offer or a second offer).
- **Work time is system-recorded screen time** (A-12). Calls and offline work may be missing, so 45 minutes per case
  is a lower bound.
- **Document arrival is not logged.** Validation queue time before a file is opened cannot be separated from customer
  time (F-07). This becomes a data requirement.
- **The 30-day rule is inferred** from the timing pattern (A-14) and should be confirmed in the system configuration
  with the Product Owner (INT-06 follow-up).
- **Online-only offers are a small group** (2,026 offers; 447 first offers), so their rates are less precise.
