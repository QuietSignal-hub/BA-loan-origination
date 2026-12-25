# Project Charter and Business Case: Loan Origination Process Improvement

| Field | Value |
|---|---|
| Document ID | MCF-LO-01 |
| Client | Meridian Consumer Finance (fictional name; real process data, see §2) |
| Sponsor | Head of Consumer Lending (SH-01) |
| Author | Jayesh, Business Analyst |
| Version | 1.0 |
| Status | Approved for Phase 2 (simulated sign-off) |
| Date | 2026-12-25 |

> **Summary.** Meridian loses too many loan applicants between application and decision. In 2016,
> **31,509** online-system applications produced only **17,228** accepted loans (**54.7%**). A third of
> applications (**10,431**, **33.1%**) were cancelled, and in **90.8%** of those cancellations the customer
> never returned an offer. Nearly half of all applications (**47.6%**) went through at least one
> incomplete-documents loop. This engagement will measure the as-is process from the system's own event log, find
> the root causes, design a to-be process with the system changes it needs, specify them to build-ready level
> (BRD, backlog, UAT), and quantify the benefits.
>
> All figures in this charter are **preliminary**, from the Phase 1 data scan
> (`data/processed/profile/discovery_headlines.csv`). The formal baseline, on closed cases, is in
> [doc 05 §8](05_as_is_analysis.md#8-kpi-baseline) (for example KPI-01 = 54.85% of closed cases).

---

## 1. Problem statement

The Head of Consumer Lending reports that the online loan channel is "leaking" applicants: applications are
cancelled or never completed, offers go unanswered, and incomplete-document loops slow decisions. A first scan of
the 2016 event log confirms the scale of the problem:

| Signal | 2016 value | Source |
|---|---|---|
| Applications filed | 31,509 | `profile/dataset_summary.csv` |
| Ended in an accepted loan (`A_Pending`) | 17,228 (54.7%) | `profile/discovery_headlines.csv` |
| Cancelled (`A_Cancelled`) | 10,431 (33.1%) | same |
| …of which the customer never returned an offer | 9,472 (90.8% of cancellations) | same |
| Denied by Meridian (`A_Denied`) | 3,752 (11.9%) | same |
| Applications with at least one incomplete-file loop (`A_Incomplete`) | 15,003 (47.6% of all; 68.6% of those validated) | same |
| Median days, first to last event: accepted / cancelled | 14.8 / 31.6 | same |

**Problem statement (one line):** *One in three loan applications is cancelled, mostly because the customer never
returns the offer, and two in three files that reach validation need rework for missing documents. This costs
Meridian loans it could have written and staff time it does not need to spend.*

## 2. Data source and method

- **Process data (real):** BPI Challenge 2017 event log, published by 4TU.ResearchData
  (DOI [10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b](https://doi.org/10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b)).
  It covers all loan applications filed through a Dutch financial institute's online system in 2016, with events
  up to 1 Feb 2017: **1,202,267 events, 31,509 applications, 42,995 offers, 26 activities, 149 resource IDs**.
  In this project the institute is presented under the fictional name *Meridian Consumer Finance*.
- **Simulated content:** stakeholder interviews and all cost figures are **simulated for portfolio purposes** and
  labelled as such wherever they appear (assumption A-10).
- **Method:** process mining (Python, pm4py), KPI baselining, root cause analysis, BPMN to-be design, BRD,
  Jira backlog, RTM, UAT, and an Excel benefits model.

## 3. Business objectives

| ID | Objective | Linked problem |
|---|---|---|
| OBJ-01 | Convert more applications into accepted loans | 54.7% end in `A_Pending` |
| OBJ-02 | Reduce applications cancelled because the customer did not respond to an offer | 9,472 cancelled without a returned offer |
| OBJ-03 | Get complete files right the first time and cut incomplete-document rework | 68.6% of validated files hit `A_Incomplete` |
| OBJ-04 | Shorten the time from application to decision | Median 14.8 days to an accepted loan (first to last event; refined in Phase 2) |
| OBJ-05 | Reduce staff effort per application (touches, hours of work) | To be baselined in Phase 2 |

## 4. Success KPIs

Targets are **not** set from opinion. They will be set at the end of Phase 2 from what the process already
achieves for its best-performing segment (for example, the top-quartile variant or loan segment), and confirmed in
the benefits case (doc 12).

| ID | KPI | Definition (to be locked in Phase 2) | Preliminary baseline | Objective |
|---|---|---|---|---|
| KPI-01 | Application conversion rate | Cases reaching `A_Pending` ÷ closed cases | 54.7% of all cases | OBJ-01 |
| KPI-02 | Cancellation rate | Cases ending `A_Cancelled` ÷ closed cases | 33.1% of all cases | OBJ-02 |
| KPI-03 | Offer return rate | Cases with at least one `O_Returned` ÷ cases with an offer sent | 69.1% of all cases | OBJ-02 |
| KPI-04 | Offer acceptance rate | Offers reaching `O_Accepted` ÷ offers sent | Phase 2 | OBJ-01 |
| KPI-05 | First-time-complete rate | Validated cases with no `A_Incomplete` ÷ validated cases | 31.4% (100% − 68.6%) | OBJ-03 |
| KPI-06 | End-to-end cycle time | Application created → decision (`A_Pending` / `A_Denied` / `A_Cancelled`), median and P90 | Phase 2 | OBJ-04 |
| KPI-07 | Time to first offer | Application created → first `O_Sent` | Phase 2 | OBJ-04 |
| KPI-08 | Touches per case | Staff work sessions (start or resume of a `W_` item) per case, excluding system account `User_1` | Phase 2 | OBJ-05 |
| KPI-09 | Work vs. wait ratio | Active work time on `W_` items ÷ case cycle time | Phase 2 | OBJ-04, OBJ-05 |

## 5. Hypotheses to test (Phase 2)

These come from the sponsor's brief and the interviews. They are **tested, not assumed**. Phase 2 reports each as
supported, partly supported or rejected, with evidence.

| ID | Hypothesis | Test in Phase 2 |
|---|---|---|
| H-01 | Incomplete-file rework loops drive cycle time | Compare cycle time for cases with 0, 1, 2+ `A_Incomplete`; share of total wait time inside the loop |
| H-02 | Offers sent by mail convert worse or slower than online offers | Return rate, acceptance rate and time to return for `O_Sent (mail and online)` vs `O_Sent (online only)`, controlled for loan size and type |
| H-03 | Customers who are not followed up promptly after an offer drop out | Time from `O_Sent` to first `W_Call after offers` work vs. cancellation rate |
| H-04 | Workload and handoffs between staff add waiting time | Handoffs per case and staff queue size at the time of each step vs. waiting time |
| H-05 | Multiple offers per application improve conversion (added by BA) | Conversion for 1 vs 2+ offers; 27.2% of cases get more than one offer |
| H-06 | Staff-created applications behave differently from online-submitted ones (added by BA) | Funnel and cycle time for 20,423 online vs 11,086 staff-created applications |

## 6. Scope

| In scope | Out of scope |
|---|---|
| Online consumer loan origination, from application creation to final decision (`A_Pending`, `A_Denied`, `A_Cancelled`) | Payout, loan servicing, collections (`W_Personal Loan collection` appears in only 2 cases) |
| Both application types: New credit (28,120) and Limit raise (3,389) | Credit-scoring model design and pricing policy |
| All loan goals (14 values, e.g. Car 9,328, Home improvement 7,669) | Marketing and lead generation before an application exists |
| Work items: leads, completion, offer follow-up, validation, incomplete-file calls, fraud assessment | Core banking or general ledger changes |
| Loan origination system changes needed by the to-be process (requirements level) | Vendor selection and detailed technical design |
| Benefits case, change and training plan | Implementation and go-live (the backlog and UAT are handed to delivery) |

## 7. Deliverables

| Phase | Deliverables | Doc |
|---|---|---|
| 1 Discovery | Charter, stakeholder analysis and RACI, SIPOC, elicitation plan and interview notes | 01–04 |
| 2 As-is | Process mining, KPI baseline, as-is BPMN, root cause (fishbone, 5 Whys), gap analysis, Power BI baseline dashboard | 05–06 |
| 3 To-be | To-be BPMN, solution options, BRD | 07–08 |
| 4 Delivery | Jira backlog (CSV), release plan, RTM, UAT plan and test cases | 09–11 |
| 5 Benefits and change | Benefits case with Excel ROI and sensitivity model, change and training plan | 12–13 |
| Close | README, BA Case Pack PDF | — |

## 8. Indicative timeline (simulated engagement plan)

| Week | Milestone | Exit criterion |
|---|---|---|
| 1 | Discovery complete | Charter signed off; interviews held |
| 2–3 | As-is baseline | KPI baseline and root causes reviewed with sponsor |
| 4 | To-be agreed | Solution option chosen; BRD reviewed |
| 5 | Build-ready backlog | Backlog, RTM and UAT approved by Product Owner |
| 6 | Benefits signed off | Benefits case accepted by Finance and sponsor |

## 9. Constraints

- **Data:** one year of applications (2016) with events to 1 Feb 2017; no cost, staffing-roster, customer
  demographic or communication-content data. Staff are anonymised (`User_x`) with no role attribute.
- **Regulation:** EU consumer credit and data-protection rules (Consumer Credit Directive, GDPR) apply to any
  process or system change: affordability checks, customer information duties, audit trail, data minimisation.
- **Time:** six-week engagement; requirements and UAT design only, no build.
- **Systems:** changes must work within the existing loan origination system and its workflow engine
  (the same system that writes the event log).

## 10. Assumptions

Logged in [`assumptions.md`](assumptions.md). The key ones for this charter:

- A-02: 98 cases open at extract are excluded from outcome rates in Phase 2.
- A-03: `User_1` is the online system account, not a person.
- A-04 / A-05: `A_Accepted` = accepted for processing; `A_Pending` = successful outcome.
- A-10: client name, interviews and costs are simulated for portfolio purposes.

## 11. Risks

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R-01 | Event meanings misread (e.g. `A_Accepted` vs `O_Accepted`) lead to wrong KPIs | Medium | High | Validate event semantics against sample traces and the dataset documentation before baselining (A-04, A-05) | BA |
| R-02 | Role lanes inferred from work items do not match real roles | Medium | Medium | Test staff overlap across work items in Phase 2; state the inference in the BPMN legend (A-09) | BA |
| R-03 | Correlation read as causation in root cause analysis | Medium | High | Compare like-for-like segments (loan size, type, goal); report rejected hypotheses | BA |
| R-04 | Benefits overstated | Medium | High | Base targets on achieved best-quartile performance; sensitivity ranges on every cost assumption | BA, Finance |
| R-05 | Front-line resistance to changed follow-up and document rules | Medium | Medium | Involve Loan Officers and Validators in to-be design; change and training plan (doc 13) | Head of Lending |
| R-06 | Regulatory constraints rule out a preferred option (e.g. automated reminders, digital document upload) | Low | High | Compliance (SH-07) reviews to-be design and BRD before sign-off | Compliance |
| R-07 | IT capacity limits what can be built in the first release | Medium | Medium | MoSCoW priorities; MVP release defined in the release plan (doc 09) | Product Owner |
| R-08 | Seasonality: case volumes vary from 2,068 to 3,085 per month | Low | Low | Report KPIs by month as well as for the year | BA |

## 12. Business case (initial)

**Why act now.** In 2016, 9,472 applications were cancelled after an offer was made but before the customer
returned it. Each one is a loan Meridian had already decided it was willing to make. Separately, 15,003
applications needed at least one incomplete-file loop, each adding calls and re-validation work. Recovering even a
small share of the first group, and removing part of the second, has direct revenue and capacity value.

**How value will be measured.** The benefits case (doc 12) will convert KPI improvements into (a) additional
accepted loans × average margin and (b) staff hours saved × hourly cost, against one-time build and run costs, with
ROI, payback and sensitivity. Cost inputs will be **simulated for portfolio purposes** and documented in
`assumptions.md`.

## 13. Governance and approval

| Role | Name (simulated) | Responsibility | Sign-off |
|---|---|---|---|
| Sponsor | Head of Consumer Lending (SH-01) | Owns objectives and benefits; approves charter and to-be | Approved (simulated) |
| Product Owner | IT / Product Owner, Loan Origination (SH-06) | Owns backlog and release plan | Reviewed (simulated) |
| Business Analyst | Jayesh | Analysis, requirements, traceability, UAT design | Author |
| Compliance | Compliance Officer (SH-07) | Regulatory review of to-be and BRD | Consulted |

*Sign-offs are simulated for portfolio purposes.*
