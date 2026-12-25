# Change Management and Training Plan

| Field | Value |
|---|---|
| Document ID | MCF-LO-13 |
| Version | 1.0 |
| Status | Approved by sponsor (simulated) |
| Owner | Jayesh, Business Analyst |
| Accountable | Head of Consumer Lending (SH-01), per RACI |
| Date | 2026-12-25 |

> **Summary.** The change touches **148 staff** who appear in the 2016 log: 95 whose main work is Loan Officer
> work, 50 mainly Validators and 3 fraud specialists. It also touches the contact center and every applicant. The
> biggest behaviour changes are three:
>
> - Loan Officers stop making one call to every customer around day 4 and work a ranked queue from day 7.
> - Validators record *what* is missing, every time, and own their cases end to end.
> - Customers sign and upload online instead of posting paper.
>
> The plan follows ADKAR (Awareness, Desire, Knowledge, Ability, Reinforcement), is phased with the three releases,
> and budgets **6 training hours per staff member** (the base training cost of €39,960 in the Option B estimate).
> Adoption is tracked with eight KPIs. If they are below target, the benefits in doc 12 will not happen, so they are
> reviewed weekly for the first 8 weeks after each release.
>
> *Meridian is fictional; staff numbers come from the real event log (`mining/staff_primary_lane.csv`). Targets
> marked "proposed" would be agreed with the sponsor in a real engagement.*

---

## 1. Change impact assessment

Impact: **H** high (new way of working), **M** medium (new steps in a familiar task), **L** low (awareness only).

| Group | Size | From (as-is) | To (to-be) | Release | Impact |
|---|---|---|---|---|---|
| Loan Officers | 95 staff mainly in this lane | Post + online offer; one call around day 4 to almost every customer; list order | Digital offer by default; no routine day-4 call; ranked follow-up queue from day 7; record every call outcome; same-day call-back for online applicants; named case owner | R1, R2, R3 | **H** |
| Validators | 50 staff mainly in this lane | Phone chasing for missing documents; "incomplete" with no reason; files passed between validators | Reason codes on every incomplete status; reject documents with a reason; only complete files reach the queue; named validator per case | R1, R3 | **H** |
| Fraud team | 3 specialists | Fraud check on flagged files | Same check; formal fraud hold blocks approval and reminders; uploads of flagged cases routed to fraud | R3 | **M** |
| Team leads | Per team | Manual queue balancing | Aged-offer list; reassignment with reason; pre-check override; KPI dashboard reviews | R2, R3 | **M** |
| Contact center | Agents handling loan calls | Cannot see missing documents; transfers calls | Read-only status and missing-items view; answers "what do I still need to send?" first time | R3 | **M** |
| Applicants | 31,509 in 2016 | Paper offer by post; unclear document needs; silent cancellation at day 30 | E-sign online; checklist up front; upload in portal; reminders on days 3/7/14; notice on day 25 with an extension option | R1, R2, R3 | **H** (experience) |
| Compliance | Compliance officers | n/a | Approve reminder wording, consent basis, e-signature level, DPIA | R1–R3 | **L** |
| IT operations | Support team | n/a | Monitor e-signature, SMS and upload integrations | R2, R3 | **M** |

## 2. Approach: ADKAR by release

| Stage | What we do | When |
|---|---|---|
| **Awareness** (why change) | Share the as-is evidence with every team: one in three applications cancelled, 7,934 silent auto-cancellations, 68.6% of files incomplete. "The data, not a consultant's opinion." | 4 weeks before R1 |
| **Desire** (want to change) | Show what it means for each role: fewer pointless chase calls, fewer re-reads, complete files. Involve Loan Officers and Validators in reminder wording and checklist content. Name change champions. | 3 weeks before each release |
| **Knowledge** (how) | Role-based training (section 4); quick-reference cards; sandbox practice with the UAT test clock | 1–2 weeks before each release |
| **Ability** (do it) | Floor-walkers (champions) for the first two weeks; daily stand-up on issues; FAQ updated daily | First 2 weeks after each release |
| **Reinforcement** (keep it) | Adoption KPIs on the dashboard; team-lead coaching; recognition for teams that hit targets; benefits review at the R1 gate | From week 1 after go-live |

**Change network:** one champion per 10–12 staff in each Loan Officer and Validator team, plus one in the
contact center. Champions attend UAT (doc 11), so they know the system before their colleagues do.

## 3. Communication plan

| When | Audience | Message | Channel | Sender |
|---|---|---|---|---|
| R1 − 4 weeks | All loan staff | Why we are changing: the 2016 evidence and the goal (more accepted loans, less rework) | Town hall + one-page summary | Head of Consumer Lending |
| R1 − 3 weeks | Loan Officers, Validators | What changes for you in R1; ask for input on reminder and checklist wording | Team meetings | Team leads + BA |
| R1 − 1 week | All loan staff | Go-live date, training done, where to get help | E-mail + intranet | Product Owner |
| R1 go-live | Applicants | New digital offer and reminder messages | In-product (offer e-mail, reminders) | Meridian |
| R1 + 6 weeks | All loan staff, sponsor | First results vs baseline (KPI-02, KPI-03); gate decision | Dashboard review + e-mail | Head of Consumer Lending |
| R2 − 3 weeks | Loan Officers, team leads | Ranked queue, e-signature, SMS, call-back: what and why | Team meetings + demo | BA + champions |
| R3 − 4 weeks | All staff, contact center | Portal, pre-check, case ownership | Town hall + demo | Head of Consumer Lending |
| Monthly | All loan staff | KPI and adoption update; what we changed based on feedback | Dashboard + newsletter | Operations manager |

## 4. Training plan

Budget: 6 hours per staff member on average across the three releases (option parameter for Option B). Format:
short virtual sessions plus hands-on practice in the UAT environment.

| Module | Audience | Content | Duration | Release | Material |
|---|---|---|---|---|---|
| T1 Why we are changing | All staff | As-is evidence, to-be process, targets | 0.5 h | R1 | Slides, one-pager |
| T2 Digital offers and reminders | Loan Officers | Digital default, paper on request, reminder schedule, pre-cancel notice, cancellation reasons | 1 h | R1 | Quick-reference card, sandbox |
| T3 Recording missing items | Validators | Reason codes; what "complete" means per checklist | 1 h | R1 | Checklist guide, sandbox |
| T4 Ranked follow-up and call outcomes | Loan Officers, team leads | Using the priority queue from day 7; recording outcomes; extensions; call-back SLA | 1.5 h | R2 | Call guide, sandbox |
| T5 E-signature and SMS consent | Loan Officers, contact center | How customers sign; consent rules; handling questions | 0.5 h | R2 | FAQ |
| T6 Document hub and pre-check | Validators, team leads | Portal uploads, rejecting documents, pre-check and override, case ownership and reassignment | 1.5 h | R3 | Sandbox, process map |
| T7 Fraud hold | Fraud team, Validators | Hold rules, routing of uploads, clearing the hold | 0.5 h | R3 | Rule sheet |
| T8 Contact-center view | Contact center | Reading status and missing items; first-call answers | 0.5 h | R3 | Quick-reference card |
| T9 KPI dashboard | Team leads, managers | Reading KPI-01 to KPI-09 and adoption KPIs; coaching from data | 1 h | R3 | Dashboard guide |

## 5. Adoption KPIs

Measured from the new event-log activities (DR-11) and data fields. Reviewed weekly for 8 weeks after each release,
then monthly.

| ID | Adoption KPI | Target | Basis | Release |
|---|---|---|---|---|
| AK-01 | Share of offers sent digitally | ≥ 95% | A-29 (base) | R1 |
| AK-02 | Incomplete statuses with a reason code | 100% | BRULE-14 (system-enforced) | R1 |
| AK-03 | Follow-up calls with an outcome recorded | 100% | FR-17 (system-enforced) | R1 |
| AK-04 | Unreturned offers called by day 14 | ≥ 80% (proposed) | Offers still out at day 14 return 32.4% of the time (doc 05) | R2 |
| AK-05 | Online submissions called back within SLA | ≥ 90% (proposed) | BRULE-09 | R2 |
| AK-06 | Offers signed by e-signature (of returned offers) | ≥ 85% (proposed) | TB-01 | R2 |
| AK-07 | Documents received through the portal | ≥ 80% (proposed) | TB-02 | R3 |
| AK-08 | Cases with one validator from first validation to decision | ≥ 85% (proposed) | BRULE-08 | R3 |

Business KPIs (KPI-01 to KPI-09) and benefits are tracked in the benefits realisation plan (doc 12 §7).

## 6. Resistance and mitigation

| Likely concern | Group | Mitigation |
|---|---|---|
| "Dropping the day-4 call will lose customers" | Loan Officers | Show the evidence: offers still out at day 7 were returned 58.9% of the time if called and 61.2% if not. Reminders now cover days 3 and 7. Review after 6 weeks. |
| "Reason codes slow me down" | Validators | Picklist, not free text; codes drive the customer's missing-items list, so fewer chase calls later |
| "Ranked queue tells me who to call; I know my customers" | Loan Officers | Simple, visible ranking rules (BRULE-06); weights reviewed with champions after 3 months |
| "Case ownership means I can't hand off when busy" | Validators | Team-lead reassignment with reason (FR-23); workload allocation (FR-24) |
| "Digital excludes some customers" | Customers, contact center | Paper on request (FR-05); agent-assisted journey; accessibility (NFR-10) |
| "Faster process weakens fraud checks" | Fraud team | Fraud hold rules (BRULE-11) tested in UAT (TC-18); no control removed |

## 7. Go-live readiness checklist (per release)

| Item | Owner |
|---|---|
| UAT signed off (doc 11) | Head of Consumer Lending |
| Training completion ≥ 90% of the affected staff | Team leads |
| Champions briefed and rota for floor-walking set | Change lead (BA) |
| Customer messages approved by Compliance | Compliance |
| Dashboard shows baseline and adoption KPIs | Data/BI |
| Support and escalation path published | IT operations |
| Rollback plan agreed | Product Owner |

## 8. Sustainment

- **Process owner:** Head of Consumer Lending. Monthly KPI and adoption review, with the Validation lead and
  Operations manager.
- **Continuous improvement:** quarterly process-mining refresh on the new event log (scripts 01–04 re-run), so the
  next bottleneck is found from data, as this one was.
- **Rule tuning:** reminder days, priority weights and checklist rules are business-configurable (NFR-12) and reviewed
  quarterly using the contact-outcome and reason-code data (DR-04, DR-05).
- **Benefits check:** Finance validates realised benefits at 6 and 12 months after Release 3 (doc 12 §7).
