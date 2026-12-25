# Stakeholder Analysis and RACI

| Field | Value |
|---|---|
| Document ID | MCF-LO-02 |
| Version | 1.0 |
| Status | Baselined |
| Owner | Jayesh, Business Analyst |
| Date | 2026-12-25 |

> **Summary.** Eleven stakeholder groups are affected by the loan origination change. Three need to be **managed
> closely**: the Head of Consumer Lending (sponsor), the IT / Product Owner, and the Back-office Validation lead,
> whose team carries the incomplete-file rework. Compliance and Finance are **kept satisfied** with reviews at
> decision points. Loan Officers and the Contact Center are the
> largest user groups and are **kept informed and involved** in design. The RACI at the end assigns one
> Accountable owner to every engagement deliverable.
>
> *Stakeholder names and attitudes are **simulated for portfolio purposes**. Workload figures come from the real
> event log (`data/processed/profile/activity_counts.csv`).*

## 1. Stakeholder register

Work-item volumes show how much of the 2016 process each group touches. Role-to-work-item mapping is
assumption A-09.

| ID | Stakeholder | Role in the process | What they need from the project | Evidence of involvement (2016 log) | Influence | Interest | Current attitude (simulated) |
|---|---|---|---|---|---|---|---|
| SH-01 | Head of Consumer Lending | Sponsor; owns loan volume and conversion targets | Fewer lost applicants, faster decisions, a costed case | Accountable for all 31,509 applications | High | High | Champion |
| SH-02 | Loan Officers (front office) | Handle leads, complete applications, create offers, call customers after offers | Fewer pointless chase calls; clear priority list | `W_Complete application` in 31,509 cases; `W_Call after offers` in 31,362 cases | Medium | High | Supportive, wary of new targets |
| SH-03 | Back-office Validators | Validate returned files; chase missing documents | Complete files on first submission | `W_Validate application` in 21,870 cases; `W_Call incomplete files` in 15,003 cases | Medium | High | Supportive |
| SH-04 | Back-office Validation lead | Runs the validation queue and staffing | Predictable queue, fewer re-validations | As SH-03 | High | High | Supportive |
| SH-05 | Fraud team | Assess potential fraud on flagged applications | No loss of fraud controls; clear hand-back rules | `W_Assess potential fraud` in 303 cases | Medium | Medium | Neutral; protective of controls |
| SH-06 | IT / Product Owner, Loan Origination System | Owns the system, workflow engine and backlog | Build-ready requirements, realistic release scope | System writes every event; `User_1` (system account) records 12.3% of events | High | High | Supportive, capacity-constrained |
| SH-07 | Compliance Officer | Consumer credit and data-protection compliance | Changes keep affordability checks, disclosures, audit trail, GDPR | All decisions (`A_Pending`, `A_Denied`) | High | Medium | Cautious |
| SH-08 | Customer Contact Center | Inbound customer calls; outbound reminders where assigned | Customers who know what to send and when | Indirect; supports offer and document follow-up | Low | Medium | Neutral |
| SH-09 | Applicants (customers) | Apply online or through staff; accept offers; send documents | A simple, fast, clear process | 20,423 online submissions; 11,086 staff-created | Low (individually) | High | Not consulted directly; voice via complaints and drop-off data |
| SH-10 | Finance / Business Performance | Validates benefits and costs | Defensible ROI and payback | Benefits case (Phase 5) | Medium | Medium | Neutral |
| SH-11 | Data and BI team | Owns reporting and the event-log extract | Reusable KPI definitions and dashboard | Provides extract; will own Power BI dashboard | Low | Medium | Supportive |

## 2. Power / interest map

```mermaid
quadrantChart
    title Stakeholder power / interest
    x-axis Low interest --> High interest
    y-axis Low power --> High power
    quadrant-1 Manage closely
    quadrant-2 Keep satisfied
    quadrant-3 Monitor
    quadrant-4 Keep informed
    SH-01 Head of Lending: [0.92, 0.95]
    SH-06 IT Product Owner: [0.80, 0.82]
    SH-04 Validation lead: [0.78, 0.68]
    SH-07 Compliance: [0.45, 0.85]
    SH-10 Finance: [0.40, 0.60]
    SH-02 Loan Officers: [0.88, 0.40]
    SH-03 Validators: [0.82, 0.32]
    SH-05 Fraud team: [0.55, 0.42]
    SH-09 Applicants: [0.90, 0.15]
    SH-08 Contact Center: [0.55, 0.20]
    SH-11 Data and BI: [0.40, 0.22]
```

*(Renders on GitHub. In Confluence, use the table below or the draw.io version.)*

| Quadrant | Stakeholders | Engagement approach |
|---|---|---|
| **Manage closely** (high power, high interest) | SH-01, SH-06, SH-04 | Weekly checkpoint; review every artifact; sign-off on charter, to-be, BRD |
| **Keep satisfied** (high power, lower interest) | SH-07, SH-10 | Targeted reviews at decision points (to-be, BRD, benefits); no surprises |
| **Keep informed / involve** (lower power, high interest) | SH-02, SH-03, SH-05, SH-09 | Interviews, to-be design workshop, UAT participation, show-and-tell |
| **Monitor** (lower power, lower interest) | SH-08, SH-11 | Fortnightly update; consult on specific items (reminder scripts, dashboard) |

## 3. Communication plan

| Audience | What | Format | Frequency | Owner |
|---|---|---|---|---|
| SH-01 Sponsor | Progress, findings, decisions needed | 30-min checkpoint + one-page status | Weekly | BA |
| SH-06 Product Owner | Requirements, backlog, release scope | Backlog refinement session | Weekly from Phase 3 | BA |
| SH-07 Compliance | Regulatory impact of to-be and BRD | Review meeting + written comments | Phase 3 and 4 gates | BA |
| SH-02, SH-03, SH-04 Front and back office | As-is findings, to-be design, UAT | Workshop / show-and-tell | Once per phase | BA, Validation lead |
| SH-05 Fraud | Fraud-flag rules in to-be | Working session | Phase 3 | BA |
| SH-10 Finance | Benefits model and assumptions | Model walkthrough | Phase 5 | BA |
| All | Release notes and training | Email + intranet page | At release | Head of Lending |

## 4. RACI matrix

**R** = Responsible (does the work) · **A** = Accountable (one per row, signs off) · **C** = Consulted · **I** = Informed

| Deliverable / decision | SH-01 Head of Lending | BA (Jayesh) | SH-06 IT / PO | SH-02 Loan Officers | SH-03/04 Validation | SH-05 Fraud | SH-07 Compliance | SH-08 Contact Center | SH-10 Finance | SH-11 Data/BI |
|---|---|---|---|---|---|---|---|---|---|---|
| Project charter | **A** | R | C | I | I | I | C | I | I | I |
| Stakeholder analysis and RACI | **A** | R | C | I | I | I | I | I | I | I |
| Interviews and elicitation | I | **A/R** | C | C | C | C | C | C | I | I |
| Event-log extract and data access | I | C | C | — | — | — | C | — | — | **A/R** |
| As-is process mining and KPI baseline | I | **A/R** | C | C | C | I | I | I | I | C |
| Root cause and gap analysis | **A** | R | C | C | C | C | I | C | I | I |
| To-be process design | **A** | R | C | C | C | C | C | C | I | I |
| Solution option selection | **A** | R | C | I | I | I | C | I | C | I |
| BRD | C | R | **A** | C | C | C | C | I | I | C |
| Jira backlog and release plan | C | R | **A** | I | I | I | I | I | I | I |
| Requirements traceability matrix | I | **A/R** | C | I | I | I | C | I | I | I |
| UAT plan and test cases | C | R | **A** | C | C | C | C | I | I | I |
| UAT execution and sign-off | **A** | R | C | R | R | R | C | I | I | I |
| Benefits case | **A** | R | C | I | I | I | I | I | C | C |
| Change management and training | **A** | R | C | C | C | C | I | C | I | I |
| Power BI KPI dashboard | I | R | I | I | I | I | I | I | I | **A** |

*Consistency check:* every row has exactly one **A**. Rows where the BA is both accountable and responsible are
analysis artifacts the BA owns end to end.
