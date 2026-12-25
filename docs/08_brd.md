# Business Requirements Document (BRD): Loan Origination Improvement

| Field | Value |
|---|---|
| Document ID | MCF-LO-08 |
| Version | 1.0 |
| Status | Baselined for backlog refinement (simulated sign-off) |
| Owner | Jayesh, Business Analyst |
| Accountable | IT / Product Owner, Loan Origination System (SH-06), per RACI |
| Date | 2026-12-25 |
| Solution | Option B: Digital offer and document hub, three releases (doc 07) |

> **Summary.** This BRD specifies what Meridian needs for the recommended to-be process (Option B).
>
> | Item | Count | IDs |
> |---|---|---|
> | Business requirements | 9 | BR-01 to BR-09 |
> | Functional requirements, in 7 capability areas | 30 | FR-01 to FR-30 |
> | Non-functional requirements | 15 | NFR-01 to NFR-15 |
> | Business rules | 14 | BRULE-01 to BRULE-14 |
> | Data requirements | 13 | DR-01 to DR-13 |
>
> Each functional requirement carries a MoSCoW priority, a target release (R1 / R2 / R3) and traces to a business
> requirement and to-be change (TB-xx). Rules that set timings, such as reminder days and the follow-up start day,
> are grounded in the 2016 event-log evidence and are configurable. The Jira backlog (doc 09), RTM (doc 10) and UAT
> (doc 11) are built from these IDs.
>
> *Meridian Consumer Finance is fictional; evidence figures are from the real BPI Challenge 2017 log. Items marked
> "to confirm" depend on policy decisions that a real engagement would take from the client.*

---

## 1. Purpose and scope

**Purpose.** Convert more loan applications into accepted loans and shorten time to decision by: removing the
paper-first offer, acting before unreturned offers are cancelled, getting documents right first time, and giving
each case one owner. The controls stay as they are.

| In scope | Out of scope |
|---|---|
| Offer delivery and e-signature; reminders and follow-up; cancellation handling | Credit scoring, pricing and approval criteria |
| Document checklist, upload, completeness pre-check, missing-items handling | Fraud detection rules (the fraud hold and routing are in scope) |
| Case ownership and work allocation | Payout, servicing, collections |
| Online-applicant call-back | Replacement of the loan origination system (Option C, rejected) |
| New data capture and KPI reporting | Marketing communications |

**Releases** (doc 07 §5, sprint plan in doc 09): **R1** quick wins by configuration (sprints 1–2); **R2** digital offer
and follow-up (sprints 3–5); **R3** document hub and ownership (sprints 6–10, hardening sprint 11).

## 2. Stakeholders

As per the stakeholder register (doc 02). Primary users: Applicants (SH-09), Loan Officers (SH-02),
Validators (SH-03/04), Fraud team (SH-05), Contact Center (SH-08). Approvers: Product Owner (SH-06, accountable),
Head of Consumer Lending (SH-01), Compliance (SH-07, consulted).

## 3. Business requirements

| ID | Business requirement | Objective | Measured by (doc 05 baseline) | Gap |
|---|---|---|---|---|
| BR-01 | Convert a higher share of applications into accepted loans | OBJ-01 | KPI-01 conversion 54.85% | GAP-02, GAP-08 |
| BR-02 | Reduce applications cancelled because the offer was not returned | OBJ-02 | KPI-02 cancellation 33.21%; 7,934 auto-cancellations | GAP-02, GAP-03 |
| BR-03 | Shorten the time customers take to return a signed offer | OBJ-04 | Median 7.83 days offer → return | GAP-01 |
| BR-04 | Receive complete files first time | OBJ-03 | KPI-05 first-time-complete 31.40% | GAP-04, GAP-05 |
| BR-05 | Shorten end-to-end cycle time | OBJ-04 | KPI-06 median 19.07 days (accepted loans 14.82) | GAP-06 |
| BR-06 | Reduce staff effort and handoffs per application | OBJ-05 | KPI-08 median 7 touches; median 6 staff per case | GAP-05, GAP-07 |
| BR-07 | Close the conversion gap between online-form and staff-created applications | OBJ-01 | New credit 49.5% vs 60.9% | GAP-08 |
| BR-08 | Measure the process end to end, including the data the 2016 log lacked | All | n/a (data gaps F-07) | GAP-09 |
| BR-09 | Keep full regulatory compliance and existing credit and fraud controls | Constraint | No control removed; audit findings = 0 | — |

## 4. Functional requirements

Priority: **M** Must, **S** Should, **C** Could, **W** Won't (this release). Release: R1 / R2 / R3.

### 4.1 Digital offer and e-signature (TB-01)

| ID | Requirement | Priority | Release | BR | Rule |
|---|---|---|---|---|---|
| FR-01 | The system shall send every new offer through the digital channel by default (e-mail link to view and accept online). A postal offer shall be sent only if the customer requests it or has no valid e-mail address. | M | R1 | BR-03 | BRULE-02 |
| FR-02 | The system shall let the customer e-sign an offer online and shall record each signing status (sent, viewed, signed, declined, expired) as an event on the application. | M | R2 | BR-03 | BRULE-01 |
| FR-03 | When the customer signs one offer on an application with several open offers, the system shall withdraw the other open offers and notify the customer. | M | R2 | BR-05 | BRULE-10 |
| FR-04 | Every offer, in any channel, shall contain the required pre-contract information, generated from the same template. | M | R1 | BR-09 | — |
| FR-05 | Staff and customers shall be able to request a paper copy of an offer; the request and its reason shall be logged. | S | R1 | BR-03 | BRULE-02 |

### 4.2 Document checklist, upload and pre-check (TB-02)

| ID | Requirement | Priority | Release | BR | Rule |
|---|---|---|---|---|---|
| FR-06 | The system shall generate a document checklist for each application from its application type, loan goal and requested amount, and include it in the application confirmation and in every offer message. | M | R1 | BR-04 | BRULE-07 |
| FR-07 | The customer shall be able to upload documents in the portal against each checklist item (PDF, JPG, PNG, up to 10 MB per file). The system shall timestamp each upload (document-received time). | M | R3 | BR-04 | — |
| FR-08 | When an offer is signed or returned, the system shall check automatically that every mandatory checklist item has an accepted upload. Complete files go to the validation queue; incomplete files trigger the missing-items list (FR-11) without a validator touching them. | M | R3 | BR-04, BR-06 | BRULE-12 |
| FR-09 | A validator shall be able to reject an uploaded document with a reason code (illegible, expired, wrong document, inconsistent data), which adds the item to the missing-items list. | M | R3 | BR-04 | BRULE-14 |

### 4.3 Missing-items handling (TB-06)

| ID | Requirement | Priority | Release | BR | Rule |
|---|---|---|---|---|---|
| FR-10 | When a validator sets an application to incomplete, the system shall require at least one missing-item reason code from a picklist. | M | R1 | BR-08 | BRULE-14 |
| FR-11 | The system shall send the customer the list of missing items (with plain-language guidance) and show it in the portal until resolved. | M | R3 | BR-04 | — |
| FR-12 | Contact-center agents shall be able to see the application status, open offers and missing-items list (read-only). | S | R3 | BR-06 | — |

### 4.4 Reminders, follow-up and cancellation (TB-03)

| ID | Requirement | Priority | Release | BR | Rule |
|---|---|---|---|---|---|
| FR-13 | The system shall send reminder messages on days 3, 7 and 14 after the most recent offer was sent, unless the offer has been signed, returned, withdrawn or cancelled. | M | R1 | BR-01, BR-02 | BRULE-03 |
| FR-14 | Reminders shall be sent by SMS where the customer has given SMS consent, otherwise by e-mail. | S | R2 | BR-02 | BRULE-04 |
| FR-15 | From day 7, unreturned offers shall appear in a follow-up work queue ranked by priority score. | M | R2 | BR-01, BR-02 | BRULE-06 |
| FR-16 | Until FR-15 is live, the follow-up queue shall list unreturned offers from day 7, oldest offer first. | M | R1 | BR-02 | BRULE-06 |
| FR-17 | Staff shall record the outcome of each follow-up attempt (reached, voicemail, no answer, customer declined, call back requested) with date and time. | M | R1 | BR-08 | — |
| FR-18 | The system shall send a pre-cancellation notice on day 25 of the offer validity period, stating the cancellation date and how to extend. | M | R1 | BR-02 | BRULE-05 |
| FR-19 | The customer shall be able to request one extension of the offer validity through the portal link or an agent. | S | R2 | BR-02 | BRULE-05 |
| FR-20 | The cancellation window, reminder days and extension length shall be configurable by a business administrator without a code change. | M | R1 | BR-02 | BRULE-01, -03, -05 |
| FR-21 | Every cancellation shall carry a reason code (no response, customer withdrew, chose another lender, affordability, other). Auto-cancellation sets "no response". | M | R1 | BR-08 | BRULE-05 |

### 4.5 Case ownership and allocation (TB-04)

| ID | Requirement | Priority | Release | BR | Rule |
|---|---|---|---|---|---|
| FR-22 | The system shall assign a named case owner when the application is completed, and a named validator at first validation. Later work items for the case shall route to these owners. | M | R3 | BR-05, BR-06 | BRULE-08 |
| FR-23 | A team lead shall be able to reassign a case, with a reason; the system shall prompt reassignment when the owner is absent for more than one working day. | S | R3 | BR-05 | BRULE-08 |
| FR-24 | New validation cases shall be allocated to the validator with the fewest open cases in the skill group. | C | R3 | BR-05 | BRULE-08 |

### 4.6 Online fast-track (TB-05)

| ID | Requirement | Priority | Release | BR | Rule |
|---|---|---|---|---|---|
| FR-25 | Every online submission shall create a call-back task for a Loan Officer with a due time. | M | R2 | BR-01, BR-07 | BRULE-09 |
| FR-26 | The online form shall show the document checklist and validate mandatory fields before submission. | S | R2 | BR-04, BR-07 | BRULE-07 |

### 4.7 Data, MI and controls (TB-07)

| ID | Requirement | Priority | Release | BR | Rule |
|---|---|---|---|---|---|
| FR-27 | A KPI dashboard shall report KPI-01 to KPI-09 (definitions in doc 05), refreshed daily, with filters for month, application type, origin and loan goal. | M | R3 | BR-08 | — |
| FR-28 | Team leads shall receive a daily list of offers aged 20 days or more that are not yet returned. | S | R2 | BR-02 | — |
| FR-29 | Every new activity (reminder, call outcome, upload, rejection, extension, e-sign status) shall be written to the event log in the existing format, so process mining can continue. | M | R1 | BR-08 | DR-11 |
| FR-30 | A fraud flag shall place the application on hold: no approval, no acceptance reminders, uploads routed to the fraud team, customer status "under review", until the fraud team clears it. | M | R3 | BR-09 | BRULE-11 |

## 5. Non-functional requirements

| ID | Category | Requirement | Measure / acceptance |
|---|---|---|---|
| NFR-01 | Performance | Portal pages respond within 2 seconds at the 95th percentile | Load test at NFR-04 volume |
| NFR-02 | Performance | Completeness pre-check result available within 1 minute of offer return | Measured from return event to pre-check event |
| NFR-03 | Availability | Portal and e-signature journey available 99.5% per month, excluding planned maintenance 00:00–05:00 | Monitoring report |
| NFR-04 | Scalability | Handle twice the 2016 peak: 6,170 new applications per month (peak 3,085 in Aug 2016) and 1,120 returned offers per week (peak 560) | Load test |
| NFR-05 | Security | Strong customer authentication to the portal; TLS 1.2 or higher in transit; encryption at rest; malware scan on every upload | Penetration test passed before go-live |
| NFR-06 | Audit trail | Every status change, upload, rejection, reminder, call outcome, extension, assignment and decision records who, what and when; records cannot be altered | Audit log review in UAT |
| NFR-07 | Data privacy | GDPR: data minimisation, purpose limitation, retention per Meridian's retention schedule; DPIA completed before R3 | DPIA signed off by Compliance |
| NFR-08 | Consent | Reminders are service messages; SMS only with recorded consent; opt-out honoured within 24 hours | UAT TC on consent |
| NFR-09 | Regulatory | Pre-contract information in every offer; credit decisions explainable with a route to human review; e-signature at least an advanced electronic signature (eIDAS) | Compliance review |
| NFR-10 | Accessibility | Portal meets WCAG 2.1 AA | Accessibility audit |
| NFR-11 | Usability | Mobile-first portal; checklist and missing-items text in plain language; Dutch and English | Usability test with 5+ customers |
| NFR-12 | Configurability | Reminder days, cancellation window, extension length, checklist rules and priority weights maintained by a business administrator | Change made in UAT without a release |
| NFR-13 | Data quality | All events carry case ID, activity, UTC timestamp (millisecond precision) and resource; no orphan events | Daily data-quality check |
| NFR-14 | Resilience | Recovery point objective 1 hour; recovery time objective 4 hours | DR test |
| NFR-15 | Supportability | Alerts on failure of e-signature, SMS or upload integrations within 5 minutes | Operational acceptance test |

## 6. Business rules

Timing rules use the 2016 offer-return evidence (`evidence/h03_return_curve.csv`): 4.7% of returns arrive by day
3, 42.6% by day 7 and 81.8% by day 14. An offer still out at day 7 is returned 59.2% of the time, at day 14 32.4%,
at day 21 16.0%.

| ID | Rule | Rationale / evidence | Configurable |
|---|---|---|---|
| BRULE-01 | An offer is valid for 30 days from the date it was sent, unless extended under BRULE-05. | Matches the current auto-cancel behaviour (A-14), now explicit | Yes |
| BRULE-02 | Offers are sent digitally. Post is used only on customer request or when there is no valid e-mail address. | Online-only offers return in a median 1.76 days vs 7.19 by mail, with the same acceptance | No |
| BRULE-03 | Reminders go on days 3, 7 and 14 after the most recent offer was sent, and stop as soon as the offer is signed, returned, withdrawn or cancelled. | Day 3: early nudge; day 7: about half of eventual returns are still to come; day 14: one in three still-open offers will return | Yes |
| BRULE-04 | SMS only with recorded consent; otherwise e-mail. At most one message per day; none between 21:00 and 08:00. | Consent and customer experience (NFR-08) | Yes |
| BRULE-05 | A pre-cancellation notice goes on day 25. The customer may extend once by 14 days. Without return at the end of the validity period the application is cancelled with reason "no response". | Turns a silent cancel (7,934 in 2016) into an informed one | Yes |
| BRULE-06 | Offers not returned by day 7 enter the follow-up queue. Priority (R2): offer age (day 7–14 first, where return chances are highest), then offered amount, then online-form origin. Weights reviewed after 3 months of data. | Return chance drops from 59.2% (day 7) to 32.4% (day 14) and 16.0% (day 21); online applicants convert less (F-10) | Yes |
| BRULE-07 | Mandatory checklist items depend on application type, loan goal and amount band. *Illustrative, to confirm with credit policy:* New credit: identity document, proof of income, recent bank statement; Limit raise: identity document, latest payslip. | Limit-raise files are complete first time far more often (52.65% vs 28.29%) | Yes |
| BRULE-08 | A case keeps one named case owner and one named validator. Reassignment only for absence of more than one working day, or by a team lead with a reason. | Fewer staff per case goes with shorter cycle time (F-09) | Partly |
| BRULE-09 | Online-submission call-back: same working day if submitted before 15:00, otherwise by 12:00 the next working day. | Staff-created applications get an offer almost immediately and convert better (F-10) | Yes |
| BRULE-10 | A customer may hold more than one open offer on an application (to confirm maximum with credit policy). Signing one withdraws the others. | 27.2% of applications had more than one offer; up to 10 in one case | Yes |
| BRULE-11 | A fraud-flagged application cannot be approved, and acceptance reminders are suspended, until the fraud team clears it. | Keeps the fraud control intact (INT-04, simulated) | No |
| BRULE-12 | A file enters the validation queue only when every mandatory checklist item has an accepted upload, or a team lead overrides with a reason. | 68.6% of validated files looped in 2016 | No |
| BRULE-13 | Credit denials are made by an authorised validator; the system never declines automatically. | Unchanged control; explainability (NFR-09) | No |
| BRULE-14 | Every incomplete status and every rejected document carries at least one reason code. | Closes data gap F-07 | No |

## 7. Data requirements

| ID | Data item | Description | Type / values | Created by | Used for |
|---|---|---|---|---|---|
| DR-01 | Offer channel | Digital or post, with reason for post | Enum + text | FR-01, FR-05 | KPI-03, channel analysis |
| DR-02 | E-signature status | Sent, viewed, signed, declined, expired, each with timestamp | Event | FR-02 | BR-03 measurement |
| DR-03 | Document record | Case ID, checklist item, upload timestamp (document-received time), file type, status (received, accepted, rejected), reject reason | Table | FR-07, FR-09 | Pre-check, KPI-05, separating customer and queue time (A-15) |
| DR-04 | Missing-item reason codes | One or more per incomplete status | Picklist (multi) | FR-10 | Root-cause tracking of incomplete files |
| DR-05 | Contact attempt | Case ID, channel (call, e-mail, SMS), timestamp, staff ID, outcome code | Table | FR-13, FR-14, FR-17 | Follow-up effectiveness |
| DR-06 | Consent | E-mail service and SMS consent flags, with timestamp and source | Flags | Existing customer data | BRULE-04 |
| DR-07 | Cancellation reason | Reason code per cancellation | Picklist | FR-21 | KPI-02 analysis |
| DR-08 | Offer extension | Requested timestamp, new expiry date | Event | FR-19 | BRULE-05 |
| DR-09 | Case ownership | Case owner ID, validator ID, assignment history with reasons | Table | FR-22, FR-23 | Handoff KPI |
| DR-10 | Follow-up priority | Daily score and its components per queued offer | Snapshot | FR-15 | Queue audit; weight tuning |
| DR-11 | Event-log continuity | All new activities in the current event format (case ID, activity, lifecycle, timestamp, resource, origin). Proposed new activity names: `O_Signed`, `D_Uploaded`, `D_Rejected`, `C_Reminder_Sent`, `C_Call_Outcome`, `A_Extension`, `A_PreCheck_Complete`, `A_PreCheck_Incomplete` | Event | FR-29 | Process mining after go-live |
| DR-12 | KPI master data | KPI definitions, numerators, denominators and targets from doc 05 and doc 12 | Reference table | Data/BI | FR-27 dashboard |
| DR-13 | Retention class | Retention period per document and contact record type | Reference | Compliance | NFR-07 |

## 8. Reporting requirements

| Report | Audience | Frequency | Content | Requirement |
|---|---|---|---|---|
| Loan origination KPI dashboard | Head of Lending, team leads | Daily refresh | KPI-01 to KPI-09, funnel, cycle time, first-time-complete by reason code, follow-up outcomes | FR-27 |
| Aged-offer list | Team leads | Daily | Offers at day 20 or later not yet returned | FR-28 |
| Reminder and channel effectiveness | Product Owner | Monthly | Return rate and days to return by channel and reminder step | DR-02, DR-05 |

## 9. Assumptions, dependencies and constraints

| Type | ID | Item | Owner |
|---|---|---|---|
| Assumption | A-14 | The current 30-day auto-cancel exists and is configurable (to confirm) | SH-06 |
| Assumption | A-33 | The workflow engine supports timed events (reminders on day N) and notification templates | SH-06 |
| Assumption | A-34 | Customers can authenticate to a portal with existing online credentials | SH-06 |
| Dependency | D-01 | E-signature vendor selected and contracted (R2) | SH-06, Procurement |
| Dependency | D-02 | SMS gateway and consent data available (R2) | SH-06, SH-07 |
| Dependency | D-03 | Credit policy confirms checklist items (BRULE-07) and the maximum number of open offers (BRULE-10) before R1 | SH-01 |
| Dependency | D-04 | Compliance approves reminder wording, consent basis and e-signature level before R1 / R2 | SH-07 |
| Dependency | D-05 | Data/BI team builds the dashboard on DR-11 events (R3) | SH-11 |
| Constraint | — | One scrum team; releases as in doc 07 | SH-06 |
| Constraint | — | No change to credit, pricing or fraud rules | SH-01 |

## 10. Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-09 | Customers without e-mail or with low digital skills are disadvantaged | Post on request (FR-05); agent-assisted journey; accessibility (NFR-10) |
| R-10 | Reminder fatigue or complaints | Max one message a day; quiet hours (BRULE-04); monitor opt-outs |
| R-11 | Easier upload makes document fraud easier | Fraud hold (FR-30); malware scan (NFR-05); validator review unchanged |
| R-12 | Priority score is biased or ineffective | Simple transparent rules; review weights after 3 months; A/B comparison via DR-10 |

## 11. Open questions

| ID | Question | Owner | Needed by |
|---|---|---|---|
| OQ-01 | What is the exact auto-cancel configuration today (days, start event)? | SH-06 | R1 design |
| OQ-02 | Which documents are mandatory per application type and amount band? | SH-01 (credit policy) | R1 design |
| OQ-03 | What is the legal basis for SMS service reminders, and is existing consent sufficient? | SH-07 | R2 design |
| OQ-04 | Maximum number of open offers per application? | SH-01 | R2 design |
| OQ-05 | Retention period for uploaded documents of cancelled and denied applications? | SH-07 | R3 design |

## 12. Traceability preview (BR → FR)

The full objective → requirement → story → test chain is in the RTM (doc 10).

| BR | Functional requirements |
|---|---|
| BR-01 | FR-13, FR-15, FR-25 |
| BR-02 | FR-13, FR-14, FR-15, FR-16, FR-18, FR-19, FR-20, FR-28 |
| BR-03 | FR-01, FR-02, FR-05 |
| BR-04 | FR-06, FR-07, FR-08, FR-09, FR-11, FR-26 |
| BR-05 | FR-03, FR-22, FR-23, FR-24 |
| BR-06 | FR-08, FR-12, FR-22 |
| BR-07 | FR-25, FR-26 |
| BR-08 | FR-10, FR-17, FR-21, FR-27, FR-29 |
| BR-09 | FR-04, FR-30 |

## 13. Approval (simulated)

| Role | Name | Decision | Date |
|---|---|---|---|
| Product Owner (Accountable) | IT / Product Owner (SH-06) | Approved for backlog | 2026-12-23 (simulated) |
| Sponsor | Head of Consumer Lending (SH-01) | Approved | 2026-12-23 (simulated) |
| Compliance | Compliance Officer (SH-07) | Reviewed; OQ-03 and OQ-05 open | 2026-12-23 (simulated) |
