# Assumptions Log

| Field | Value |
|---|---|
| Document ID | MCF-LO-ASM |
| Version | 1.0 (Phase 5) |
| Status | Draft, living document |
| Owner | Jayesh, Business Analyst |
| Last updated | 2026-12-25 |

> **Summary.** Every assumption the engagement relies on, with its source, how it will be checked, and
> (for cost assumptions) a sensitivity range. Data assumptions are listed now. **Cost assumptions are added in Phase 5**
> and will be **simulated for portfolio purposes**, because the public dataset contains no cost data.

## 1. Data and scope assumptions (Phase 1)

| ID | Assumption | Basis | How it is checked | Status |
|---|---|---|---|---|
| A-01 | The BPI Challenge 2017 log is a complete record of applications filed through the online system in 2016 (31,509 applications, first case started 2016-01-01, last 2016-12-31). | 4TU dataset description; `profile/dataset_summary.csv` | Monthly case counts show no gaps (`profile/cases_by_start_month.csv`: 2,068 to 3,085 per month) | Accepted |
| A-02 | Events after 1 Feb 2017 are not in the log, so 98 applications with no end state (0.3%) are treated as open at extract and excluded from outcome rates where stated. | `profile/discovery_headlines.csv` | Re-stated in every KPI definition | Accepted |
| A-03 | `User_1` is the online system account, not a person. It creates every one of the 20,423 `A_Submitted` events and records 12.3% of all events. | `profile/discovery_headlines.csv` | Exclude `User_1` from staff workload and handoff analysis in Phase 2 | Accepted |
| A-04 | `A_Accepted` means the institute accepted the application for processing (it occurs in all 31,509 cases, before any offer is made). It is **not** customer acceptance. Customer acceptance of an offer is `O_Accepted`, followed by `A_Pending`. | Event order in sample traces; `profile/activity_counts.csv` | Confirmed in Phase 2: `A_Accepted` precedes `O_Create Offer` in every case (`mining/dfg_edges.csv`: `A_Accepted` → `O_Create Offer` 31,509 times) | Accepted |
| A-05 | `A_Pending` (17,228 cases) is the successful end state: offer accepted, application approved, awaiting payout. `A_Denied` is a decline by the institute; `A_Cancelled` is a cancellation, mostly for no customer response. | BPI 2017 domain description; event order | Confirmed in Phase 2: end states are mutually exclusive; 76.1% of cancellations fall 29.5 to 31.5 days after the last offer (A-14) | Accepted |
| A-06 | Amounts (`RequestedAmount`, `OfferedAmount`, `MonthlyCost`) are in euros. The log does not record currency. | Dutch source institution | Stated in every money figure | Accepted |
| A-07 | Applications without `A_Submitted` (11,086) were created by a staff user rather than through the customer's online form. The log does not say through which channel (phone, branch, partner) the request reached staff. | `profile/discovery_headlines.csv` | Treated as "staff-created"; channel not inferred | Accepted |
| A-08 | Work-item lifecycle transitions (`schedule`, `start`, `suspend`, `resume`, `complete`, `ate_abort`, `withdraw`) on `W_` events allow work time to be separated from waiting time. `A_` and `O_` events have only `complete`. | `profile/lifecycle_by_activity.csv` | Implemented in `02_process_mining.py` (254,370 staff sessions) | Accepted |
| A-09 | Role lanes for the BPMN are inferred from work items, not from an org chart (the log has no role attribute): `W_Handle leads`, `W_Complete application`, `W_Call after offers` = Loan Officer; `W_Validate application`, `W_Call incomplete files` = Back-office Validator; `W_Assess potential fraud` = Fraud team. | Activity names; no role attribute in `profile/attributes.csv` | Tested in Phase 2: 77.0% of staff do both Loan Officer and Validator work at some point, but most specialise (79 of 95 primary Loan Officers and 45 of 50 primary Validators spend 70%+ of their time in that lane). Lanes are functional roles, not teams | Accepted with caveat |
| A-10 | Meridian Consumer Finance is fictional. All stakeholder names, interviews and cost figures are **simulated for portfolio purposes**. Only the event data is real. | Project brief | Labelled in every document | Accepted |

| A-11 | A single work session longer than 8 hours is a work item left open, not work; sessions are capped at 8 hours. | Session length distribution | 0.092% of sessions exceed the cap; max 1,147.4 minutes (`mining/work_session_summary.csv`) | Accepted |
| A-12 | Work time = system-recorded work sessions. Work done outside the system (for example, calls not opened as a work item) is not counted, so work time is a lower bound. | Log structure | Stated wherever work time is used (KPI-08, KPI-09) | Accepted |
| A-13 | A follow-up call = a staff `W_Call after offers` session that starts more than 1 hour after the first offer was sent. The session opened at the moment of sending is the send itself. | Sample traces: a `W_Call after offers` session opens and suspends seconds after `O_Sent` | Sensitivity: results hold at the day-5, day-7 and day-10 landmarks (`evidence/h03_followup_landmark.csv`) | Accepted |
| A-14 | Meridian's system auto-cancels an application 30 days after the last offer if it has not been returned. Inferred from timing, not from system configuration. | 7,934 cancellations at 29.5 to 31.5 days, 99.7% by `User_1` | To confirm with the Product Owner (INT-06 follow-up) | Working assumption |
| A-15 | The validation start time (`A_Validating`) is when a validator opens the returned file, not when documents arrive. Document arrival time is not in the log. | `W_Validate application` schedule and start share a timestamp; `O_Returned` is recorded during validation | Data requirement in BRD (doc 08) | Accepted |

| A-33 | The workflow engine supports timed events (reminders on day N) and notification templates. | INT-06 (simulated) | Product Owner to confirm (BRD §9) | Working assumption |
| A-35 | Team velocity is 24 story points per 2-week sprint (one scrum team). **Simulated for portfolio purposes.** | Consistent with A-28 capacity and Option A = 2 sprints | Re-baseline after sprint 3 using actual velocity | Working assumption |
| A-36 | UAT uses synthetic test customers only (TA-01 to TA-38); no production personal data | GDPR (NFR-07) | UAT entry criteria (doc 11) | Accepted |
| A-34 | Customers can authenticate to the new portal with their existing online credentials. | INT-06 (simulated) | Product Owner to confirm (BRD §9) | Working assumption |

## 2. Cost assumptions (Phase 3, used again in Phase 5)

> ⚠️ **Simulated for portfolio purposes.** The public dataset has no cost data. These values are plausible ranges for an
> EU consumer lender, not real figures. The machine-readable source is
> [`data/assumptions/cost_assumptions.csv`](../data/assumptions/cost_assumptions.csv); effort estimates per component
> are in `option_components.csv`, option parameters in `option_parameters.csv`, evaluation scores in
> `option_scores.csv`. `scripts/05_benefits_model.py` reads them.

| ID | Parameter | Unit | Low | Base | High | Used for |
|---|---|---|---|---|---|---|
| A-20 | Blended delivery day rate | € per person-day | 500 | 650 | 850 | One-time build cost |
| A-21 | Contingency on build | % of build | 10 | 20 | 30 | One-time build cost |
| A-22 | E-signature fee | € per signed offer | 0.80 | 1.50 | 2.50 | Run cost (Option B) |
| A-23 | SMS cost | € per message | 0.04 | 0.07 | 0.10 | Run cost (Option B) |
| A-24 | Portal and document storage hosting | € per year | 20,000 | 35,000 | 60,000 | Run cost (Option B) |
| A-25 | Support and maintenance (build) | % of build per year | 15 | 20 | 25 | Run cost (Option B) |
| A-26 | SaaS lending platform subscription | € per year | 250,000 | 400,000 | 600,000 | Run cost (Option C) |
| A-27 | Fully loaded staff cost | € per hour | 35 | 45 | 55 | Training; hours saved (Phase 5) |
| A-28 | Delivery capacity per scrum team | person-days per sprint | 50 | 60 | 70 | Duration |
| A-29 | Offers sent digitally after change | % of offers | 90 | 95 | 98 | E-signature volume |
| A-30 | Reminders sent by SMS | % of reminders | 40 | 60 | 80 | SMS volume |
| A-31 | Support for configuration-only change (Option A) | % of build per year | 5 | 10 | 15 | Run cost (Option A) |
| A-32 | Platform support (Option C) | % of implementation per year | 5 | 10 | 15 | Run cost (Option C) |

**Real volume drivers** (`data/processed/options/volume_drivers.csv`): 41,733 offers sent per year; 72,296
reminders per year (applications whose offer was still out on days 3, 7, 14 and 25 in 2016); 148 staff to train.

## 3. Benefit assumptions (Phase 5)

> ⚠️ **Simulated for portfolio purposes.** Source file:
> [`data/assumptions/benefit_assumptions.csv`](../data/assumptions/benefit_assumptions.csv). Used by
> `scripts/05_benefits_model.py` and the Inputs sheet of `excel/benefits_model.xlsx`. The pessimistic scenario
> pairs pessimistic benefit inputs with the high cost scenario; the optimistic scenario does the reverse.

| ID | Parameter | Unit | Pessimistic | Base | Optimistic |
|---|---|---|---|---|---|
| A-40 | Net lifetime contribution per paid-out loan | % of offered amount | 2.0 | 3.0 | 4.0 |
| A-41 | Accepted loans that pay out | % | 90 | 95 | 98 |
| A-42 | Discount rate | % per year | 10 | 8 | 6 |
| A-43 | Adoption ramp after each release | months | 4 | 3 | 2 |
| A-44 | Share of offer-return uplift from Release 1 | % | 30 | 40 | 50 |
| A-45 | Share of incomplete-loop reduction from Release 1 | % | 20 | 30 | 40 |

**Data-anchored targets (not simulated):** KPI-03 offer return rate: 71.13% (best full month 2016) / 73.97%
(midpoint) / 76.81% (staff-created applications). KPI-05 first-time-complete: 38.71% / 45.68% / 52.65%
(limit-raise applications).

**Real model inputs** (`data/processed/benefits/inputs.csv`): 31,362 applications with an offer sent; accept ratio of
late returns 0.7593; average accepted offer €18,908.92; 5,752.1 extra staff hours a year caused by incomplete
loops; 876 cancellations while waiting for documents; accepted share of returned applications 0.7914.
