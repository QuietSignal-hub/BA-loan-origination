# Elicitation Plan and Stakeholder Interview Notes

| Field | Value |
|---|---|
| Document ID | MCF-LO-04 |
| Version | 1.0 |
| Status | Baselined |
| Owner | Jayesh, Business Analyst |
| Date | 2026-12-25 |

> **Summary.** Requirements are elicited two ways: what people **say** (seven stakeholder interviews) and what the
> system **records** (the 2016 event log). Every pain point raised in interviews is logged with an ID (PP-xx) and
> checked against the data. Where the log can test a claim, it is linked to a hypothesis (H-01 to H-06) for Phase 2.
> Where it cannot (for example, *which* documents are missing), the gap becomes a data requirement for the BRD.
>
> ⚠️ **The interview notes in section 3 are simulated for portfolio purposes.** Meridian Consumer Finance is
> fictional and no real people were interviewed. The notes were written to be consistent with what the real event log
> shows; every number quoted in a "data check" comes from `data/processed/profile/`.

---

## 1. Elicitation plan

### 1.1 Objectives

1. Understand how each role experiences the process and where they see time and applicants being lost.
2. Collect hypotheses to test with data, not conclusions to accept.
3. Capture constraints (regulatory, system, staffing) the to-be design must respect.
4. Identify data the log does not hold but the to-be process will need.

### 1.2 Techniques

| Technique | Purpose | Stakeholders | When |
|---|---|---|---|
| Document analysis | Dataset documentation, activity and attribute definitions, lending policy | BA, SH-11 | Week 1 |
| Process mining (event log) | Objective as-is: variants, timings, loops, handoffs | BA | Weeks 1–3 |
| Semi-structured interviews (45 min) | Pain points, workarounds, constraints, hypotheses | SH-01 to SH-08 | Week 1 |
| Job shadowing (half day) | See offer follow-up calls and validation in practice | SH-02, SH-03 | Week 2 |
| As-is playback workshop | Confirm process map and data findings with the people who do the work | SH-02, SH-03, SH-04, SH-05 | Week 3 |
| To-be design workshop | Co-design changes; test feasibility | SH-01 to SH-07 | Week 4 |

### 1.3 Interview schedule (simulated)

| ID | Stakeholder | Interviewee (simulated) | Date | Duration |
|---|---|---|---|---|
| INT-01 | SH-01 Head of Consumer Lending | Head of Consumer Lending | 2026-12-14 | 45 min |
| INT-02 | SH-02 Loan Officers | Senior Loan Officer | 2026-12-14 | 45 min |
| INT-03 | SH-03/04 Back-office Validation | Validation Team Lead | 2026-12-15 | 45 min |
| INT-04 | SH-05 Fraud team | Fraud Analyst | 2026-12-15 | 30 min |
| INT-05 | SH-08 Customer Contact Center | Contact Center Supervisor | 2026-12-16 | 30 min |
| INT-06 | SH-06 IT / Product Owner | Product Owner, Loan Origination System | 2026-12-16 | 45 min |
| INT-07 | SH-07 Compliance | Compliance Officer | 2026-12-17 | 30 min |

### 1.4 Core question bank

Asked in every interview, followed by role-specific questions (listed in each note).

1. Walk me through your part of the process for a typical application. What triggers your work, and what does "done" look like?
2. Where do applications wait, and what are they waiting for?
3. What causes you to redo work or contact the customer a second time?
4. Where do you think we lose applicants, and why?
5. What workarounds do you use that the system does not support?
6. What must not change (controls, rules, regulations)?
7. If you could change one thing, what would it be?
8. What data would help you do your job better that you do not have today?

### 1.5 Validation of what we heard

- Notes are played back to each interviewee within 48 hours for correction.
- Each pain point is triangulated: **(a)** raised by more than one stakeholder, **(b)** visible in the event log, or
  **(c)** not testable with the log (logged as a data gap).
- Opinions about cause ("mail offers are the problem") become hypotheses, not requirements.

---

## 2. Pain point register (summary)

*Simulated for portfolio purposes. Data checks are real (source: `data/processed/profile/`).*

| ID | Pain point | Raised in | Data check (Phase 1 scan) | Next step |
|---|---|---|---|---|
| PP-01 | Too many applications are cancelled | INT-01, INT-02 | **Confirmed in scale:** 10,431 of 31,509 cancelled (33.1%) | Phase 2: when and after what do cancellations happen |
| PP-02 | Customers do not send the offer back | INT-01, INT-02, INT-05 | **Confirmed:** 9,472 of 10,431 cancellations (90.8%) had no returned offer | H-02, H-03 |
| PP-03 | Files come back incomplete, often more than once | INT-03, INT-05 | **Confirmed:** 15,003 cases with `A_Incomplete` = 68.6% of validated cases; 23,055 `A_Incomplete` events in those 15,003 cases, i.e. repeat loops occur | H-01 |
| PP-04 | Mail offers are slow and get lost | INT-01, INT-02 | **Testable:** 31,050 cases had an offer sent by mail and online vs 1,800 online only | H-02 |
| PP-05 | Offer follow-up calls are long, repetitive and often unanswered | INT-02, INT-05 | **Consistent:** `W_Call after offers` in 31,362 cases, 191,092 events, 61,218 suspends | H-03 |
| PP-06 | Validation queue is understaffed at peaks | INT-01, INT-03 | **Testable:** monthly volume ranges from 2,068 to 3,085 new cases | H-04 |
| PP-07 | Files are passed between many people | INT-03, INT-06 | **Testable:** 148 staff user IDs in the log; handoffs measurable per case | H-04 |
| PP-08 | We do not know *which* documents are missing | INT-03, INT-05 | **Not in data:** the log has no document type or missing-reason attribute | Data requirement for BRD (missing-document reason codes) |
| PP-09 | Customers call to ask what to send and whether it arrived | INT-05 | **Not in data:** inbound contact reasons are not logged | Data requirement for BRD (contact reason capture) |
| PP-10 | Fraud checks must not be weakened by speed-ups | INT-04, INT-07 | **Context:** fraud work in 303 cases | Business rule in BRD; fraud test cases in UAT |
| PP-11 | Unanswered applications are auto-cancelled after a set period; nobody is sure of the exact rule | INT-06 | **Hint in data:** median first-to-last-event duration for cancelled cases is 31.6 days | Phase 2: measure time from last offer sent to `A_Cancelled` |
| PP-12 | Any automated reminder or decision must meet consent, disclosure and audit rules | INT-07 | Regulatory constraint, not a data question | NFRs and business rules in BRD |

---

## 3. Interview notes

> ⚠️ **All interview notes below are simulated for portfolio purposes.** They are written to reflect a realistic
> engagement and to be consistent with the real event log. No real person is quoted.

### INT-01: Head of Consumer Lending (SH-01)
*Simulated for portfolio purposes · 2026-12-14 · 45 min*

**Role-specific questions:** What targets are you held to? Where would you invest first? What does success look
like in six months?

**What we heard**
- "Our approval policy is not the problem. We make an offer to almost everyone who gets through completion, and
  then a third of them just disappear."
- Believes mailed offers are the main cause: "People wait for the letter, then forget about it."
- Believes the validation team is short-staffed in summer and that this adds days.
- Wants a figure for how many lost applications are recoverable, and what it would cost to recover them.
- Success = more accepted loans from the same application volume, without adding headcount.

**Pain points:** PP-01, PP-02, PP-04, PP-06

**Data check (real data):** Every one of the 31,509 applications received at least one offer, which supports
"we make an offer to almost everyone". Cancellations are 33.1%. Monthly new-case volume is higher from June to
October (2,995 to 3,085 per month) than in January to May (2,068 to 2,454): the summer-peak claim is testable.
The mail claim is a **hypothesis (H-02)**, not yet a finding.

**Follow-ups:** Agree that KPI targets are set from best-segment performance in Phase 2 (charter §4).

---

### INT-02: Senior Loan Officer (SH-02)
*Simulated for portfolio purposes · 2026-12-14 · 45 min*

**Role-specific questions:** How do you decide how many offers to make? How do you prioritise follow-up calls?
What happens when you cannot reach the customer?

**What we heard**
- Completes applications, creates the offer, and sends it. "The default is post plus online. Online-only is
  something we do now and then, when the customer asks for it."
- Makes a second or third offer when the customer wants a different amount or term.
- After sending, a "call after offer" task appears. "My list is long. I start a call, get voicemail, park it, and
  try again later. Some customers I chase five or six times."
- Has no view of which customers are most likely to drop out, so calls in list order.
- Does not know when an application will be cancelled automatically.

**Pain points:** PP-01, PP-02, PP-04, PP-05

**Data check (real data):** Offers sent "mail and online" in 31,050 cases vs "online only" in 1,800 cases,
consistent with "post plus online is the default". 8,559 applications (27.2%) received more than one offer.
`W_Call after offers` has 61,218 `suspend` and 29,130 `resume` transitions: the "start, park, retry" pattern is
visible in the log.

**Follow-ups:** Shadow a follow-up session (Week 2). Phase 2 to measure time from offer sent to first call
(H-03).

---

### INT-03: Validation Team Lead (SH-03 / SH-04)
*Simulated for portfolio purposes · 2026-12-15 · 45 min*

**Role-specific questions:** What makes a file incomplete? How do you chase missing items? How do you plan staffing?

**What we heard**
- "Most files are missing something: a payslip, an ID copy, a bank statement. We call the customer, wait, and
  validate again. Some files go round three times."
- The system records that a file is incomplete, but not what is missing, so the next validator often re-reads the
  whole file.
- Files move between validators when someone is off or the queue is rebalanced.
- Staffing is planned on headcount, not on forecast volume.

**Pain points:** PP-03, PP-06, PP-07, PP-08

**Data check (real data):** 21,870 applications reached validation; 15,003 of them (68.6%) had at least one
`A_Incomplete`. The 15,003 cases account for 23,055 `A_Incomplete` events, so many files loop more than once.
Only 31.4% of validated files were complete first time. The log has **no attribute for missing document type**
(`profile/attributes.csv`), which confirms PP-08 as a data gap.

**Follow-ups:** Phase 2 to measure how much waiting time sits inside the incomplete loop (H-01) and how many
different validators touch a file (H-04).

---

### INT-04: Fraud Analyst (SH-05)
*Simulated for portfolio purposes · 2026-12-15 · 30 min*

**Role-specific questions:** What triggers a fraud review? What happens to the application while you review it?
What would worry you about speeding the process up?

**What we heard**
- Fraud review is triggered for a small number of applications, flagged by rules and by validators.
- While under review, the application should not progress to a decision.
- Concern: "If you make documents easier to upload or auto-approve faster, you also make it easier for
  fraudsters. Keep a human in the loop for flagged cases."

**Pain points:** PP-10

**Data check (real data):** `W_Assess potential fraud` appears in 303 cases (3,282 events). Low volume: fraud is
a control to protect, not a main source of delay.

**Follow-ups:** Fraud hold and hand-back rules go into the BRD as business rules; fraud-flag scenarios go into UAT.

---

### INT-05: Contact Center Supervisor (SH-08)
*Simulated for portfolio purposes · 2026-12-16 · 30 min*

**Role-specific questions:** Why do loan applicants call you? What can you resolve on the first call?

**What we heard**
- Common inbound questions: "What documents do I still need to send?", "Did you receive my documents?",
  "Where is my offer?"
- Agents cannot see the missing-document list, so they transfer the call or promise a callback.
- Would welcome an automated status message to customers.

**Pain points:** PP-02, PP-03, PP-05, PP-09

**Data check (real data):** Inbound contact reasons are **not in the event log**. Consistent with the log, though:
customers wait on offers and on incomplete files (PP-02, PP-03).

**Follow-ups:** Data requirement: capture contact reason codes. Candidate to-be change: customer-facing status and
missing-document list.

---

### INT-06: Product Owner, Loan Origination System (SH-06)
*Simulated for portfolio purposes · 2026-12-16 · 45 min*

**Role-specific questions:** How does the workflow engine create and assign work? What rules are configurable?
What is the release cadence and capacity?

**What we heard**
- The workflow engine creates work items (leads, completion, call after offers, validation, incomplete files,
  fraud) and logs every state change. That log is the extract we are using.
- An application with no customer response is cancelled automatically after a configurable period. "I think it is
  around 30 days, but I would need to check the configuration."
- Offer channel (mail and online, or online only) is a field on the offer; online is technically supported for
  everyone.
- Capacity: one scrum team, two-week sprints; a first release must be small.

**Pain points:** PP-07, PP-11

**Data check (real data):** 26 distinct activities and 7 lifecycle transitions are logged (`schedule`, `start`,
`suspend`, `resume`, `complete`, `ate_abort`, `withdraw`), so work and wait time can be separated. The system
account `User_1` records 12.3% of all events. The median first-to-last-event time for cancelled cases is 31.6 days,
**consistent with**, but not proof of, a ~30-day auto-cancel rule.

**Follow-ups:** Phase 2 to measure the time from last offer sent to `A_Cancelled` and look for a cut-off.

---

### INT-07: Compliance Officer (SH-07)
*Simulated for portfolio purposes · 2026-12-17 · 30 min*

**Role-specific questions:** Which rules apply to offers, reminders and decisions? What must be auditable?

**What we heard**
- Every offer must carry the required pre-contract information, whatever the channel.
- Reminders by e-mail or SMS need a lawful basis and must respect contact preferences.
- Credit decisions must be explainable; automated declines need a route to human review.
- Every status change and decision must be in the audit trail, with who and when. Personal data must be kept
  only as long as needed.

**Pain points:** PP-10, PP-12

**Data check:** Regulatory input, not a data question. The current log already records who (`org:resource`) and
when (`time:timestamp`) for every event, a good base for audit-trail requirements.

**Follow-ups:** Compliance reviews the to-be design and BRD (RACI: Consulted). Requirements → NFRs for audit trail,
data privacy and consent.

---

## 4. Hypothesis cross-reference

| Hypothesis | Raised in | Supporting signal so far | Status |
|---|---|---|---|
| H-01 Incomplete-file loops drive cycle time | INT-03, INT-05 | 68.6% of validated files loop at least once | To test in Phase 2 |
| H-02 Mail offers convert worse or slower | INT-01, INT-02 | Channel groups are very unequal (31,050 vs 1,800 cases) | To test, like-for-like |
| H-03 Slow follow-up after an offer causes drop-out | INT-02, INT-05 | 90.8% of cancellations had no returned offer | To test in Phase 2 |
| H-04 Workload and handoffs add waiting time | INT-01, INT-03, INT-06 | 148 staff IDs; volume varies by month | To test in Phase 2 |
| H-05 Multiple offers improve conversion | INT-02 | 27.2% of cases get 2+ offers | To test in Phase 2 |
| H-06 Online vs staff-created applications differ | BA (from data) | 20,423 online vs 11,086 staff-created | To test in Phase 2 |
