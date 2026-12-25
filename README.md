# Loan Origination Process Improvement: Business Analyst Case Study

**End-to-end BA engagement on a real loan-application event log: from process mining to a tested, costed to-be process.**

**Client (fictional):** Meridian Consumer Finance · **Process:** online consumer loan origination ·
**Data:** real event log of 31,509 loan applications (2016) · **Author:** Jayesh, Business Analyst

📄 **Start here: [BA Case Pack (PDF, 20 pages)](deliverables/BA_Case_Pack.pdf)**, the recruiter summary with an
executive summary first, then the key artifacts in engagement order.

| At a glance | |
|---|---|
| Problem | 54.85% of closed applications become loans; 33.21% are cancelled; 68.6% of validated files need rework |
| Biggest finding | 7,934 applications are silently auto-cancelled 30 days after the offer, and the single follow-up call has no measurable effect |
| Recommendation | Digital offer and document hub in 3 releases, with Release 1 (configuration) first and a data-driven gate before the build |
| Value (base case) | €716,838 a year · 3-year NPV €540,263 · ROI 55.9% · payback month 20 (Release 1 alone: month 8) |
| Delivery | 30 functional + 15 non-functional requirements → 44 user stories → 36 UAT test cases, 100% traced |

---

## The problem

Meridian's Head of Consumer Lending is losing applicants: applications are cancelled or never completed, offers go
unanswered, and incomplete-document loops slow decisions. As the assigned BA, I had to measure the as-is process
from the event log, find root causes, design the to-be process and system changes, write requirements, backlog and
UAT a delivery team could build from, and quantify the benefits.

## Approach

| Phase | What I did | Key artifacts |
|---|---|---|
| 1 Discovery | Charter, stakeholder analysis, RACI, SIPOC mapped to the log, 7 interviews (simulated) with every claim checked against data | [Charter](docs/01_project_charter.md) · [Stakeholders and RACI](docs/02_stakeholder_analysis_raci.md) · [SIPOC](docs/03_sipoc.md) · [Elicitation](docs/04_elicitation_interview_notes.md) |
| 2 As-is | Process mining (pm4py) of 1.2 million events: variants, funnel, waiting time, rework, handoffs; KPI baseline; 6 hypotheses tested; fishbone, 5 Whys, gap analysis | [As-is analysis](docs/05_as_is_analysis.md) · [Root cause and gaps](docs/06_root_cause_gap_analysis.md) · [Power BI model](powerbi/README.md) |
| 3 To-be | To-be BPMN, three costed options with weighted scoring, BRD | [To-be and options](docs/07_to_be_solution_options.md) · [BRD](docs/08_brd.md) |
| 4 Delivery | Jira backlog with Given/When/Then criteria, release and sprint plan, RTM, UAT plan with edge cases | [Backlog](docs/09_user_stories_backlog.md) · [Jira CSV](jira/backlog_import.csv) · [RTM](docs/10_rtm.md) · [UAT](docs/11_uat_plan_test_cases.md) |
| 5 Benefits and change | Monthly cash-flow model, NPV, ROI, sensitivity, release gate; ADKAR change and training plan | [Benefits case](docs/12_benefits_case.md) · [Excel model](excel/benefits_model.xlsx) · [Change plan](docs/13_change_management.md) |

All documents are also available as formatted PDFs in [`deliverables/docs_pdf/`](deliverables/docs_pdf/).

## Key findings

![As-is BPMN](docs/img/as_is_bpmn.png)

| Finding | Evidence |
|---|---|
| The process waits on the customer, not on staff | Staff work 45.1 min per case; work is 0.14% of a 19.07-day median cycle; 76.9% of an accepted loan's time is customer wait |
| One loss point dominates | 9,594 offers never returned; 7,934 applications auto-cancelled by the system 30 days after the last offer (76.1% of cancellations) |
| The single follow-up call does not help | Offers still out at day 7: 58.9% returned if called vs 61.2% if not |
| Mailed offers are slower, not less persuasive | Median 7.19 vs 1.76 days to return; first-offer acceptance 43.0% vs 42.7% |
| Incomplete files drive cycle time | 68.6% of validated files loop; accepted loans take 11.14 days with no loop vs 25.41 with 3+ |
| Online applicants convert less | New credit: 49.5% vs 60.9% when staff create the application |

Two of the sponsor's beliefs turned out wrong: mailed offers do not convert worse, and calling sooner would not
help. Reporting that kept the budget away from the wrong fix.

## Recommendation and value

![To-be BPMN](docs/img/to_be_bpmn.png)

**Option B, a digital offer and document hub** (e-signature by default, reminders on days 3/7/14, risk-ranked
follow-up, document checklist with upload and automatic completeness check, one case owner), delivered in three
releases. It scores 4.0 of 5 (Option A 3.8, Option C 2.7).

![Cash flow](docs/img/cashflow.png)

| Base case (3 years) | Value |
|---|---|
| Extra accepted loans / staff hours saved per year | about 1,230 / 1,197 |
| Benefits / costs | €1,934,124 / €1,240,852 |
| NPV / ROI / payback | €540,263 / 55.9% / month 20 |
| Pessimistic / optimistic NPV | −€1,323,200 / €3,171,564 |
| Break-even | Offer return rate +2.81 points (base assumes +4.56) |

**The release gate:** Release 1 alone pays back in month 8. The R2/R3 build roughly breaks even over 3 years
(−€13,738) and adds €348,505 over 5. So R2/R3 are funded only if Release 1 lifts the offer return rate by at least
1.82 points within 8 weeks.

## Data: what is real and what is simulated

- **Real:** the **BPI Challenge 2017** event log from a Dutch financial institute, published on 4TU.ResearchData,
  DOI [10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b](https://doi.org/10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b),
  used under the 4TU General Terms of Use: 1,202,267 events · 31,509 applications · 42,995 offers · 26 activities ·
  149 resource IDs. Baselines and KPI targets come from it; targets are levels the process already reaches in some
  month or segment.
- **Fictional / simulated:** the client name *Meridian Consumer Finance*, the stakeholder interviews, and all cost and
  benefit inputs (day rate, margin, payout, run costs). These are **simulated for portfolio purposes**, labelled
  wherever they appear, and listed with low / base / high ranges in the [assumptions log](docs/assumptions.md).
- **No hand-typed statistics:** every number in every document comes from a script output and can be reproduced.

## Tools

| Tool | Used for |
|---|---|
| Python (pandas, pm4py) | Event-log parsing, process mining, KPI baseline, hypothesis tests, benefits model, document generation |
| Excel | [Live ROI model](excel/benefits_model.xlsx): scenario switch, 36-month cash flow, NPV, payback; verified against the Python model |
| Power BI | Star-schema data model, DAX measures with expected values, 5-page dashboard spec ([guide](powerbi/README.md)) |
| draw.io (BPMN 2.0) | SIPOC, as-is and to-be swim lanes, fishbones ([sources](diagrams/), [PNG previews](diagrams/png/)) |
| Jira | [CSV import](jira/backlog_import.csv) of epics and stories with points, MoSCoW priority and labels ([guide](jira/README.md)) |
| Confluence / Markdown | All BA documents in Confluence-ready Markdown |

### Screenshots (to add after import)

- `jira/screenshots/`: backlog grouped by epic, Sprint 1 board, story detail with acceptance criteria
- `powerbi/screenshots/`: executive baseline, time and waiting, offers and follow-up, rework, to-be targets
- `confluence/screenshots/`: the BA documentation space

## Reproduce

```bash
/opt/homebrew/bin/python3.12 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python scripts/01_load_eventlog.py --download   # fetch (29.7 MB), verify MD5, parse, profile
.venv/bin/python scripts/02_process_mining.py             # work sessions, case metrics, map, variants, funnel, handoffs
.venv/bin/python scripts/03_kpi_baseline.py               # KPI-01..09 baseline, by month and segment
.venv/bin/python scripts/04_root_cause_evidence.py        # hypothesis tests H-01..H-06
.venv/bin/python scripts/05_benefits_model.py             # option costs, scoring, benefits, cash flow, ROI, sensitivity
.venv/bin/python scripts/07_build_diagrams.py             # draw.io diagrams + PNG previews
.venv/bin/python scripts/08_charts.py                     # charts for the documents (docs/img)
.venv/bin/python scripts/09_powerbi_export.py             # Power BI star-schema tables
.venv/bin/python scripts/10_build_delivery_artifacts.py   # Jira CSV, backlog, RTM, UAT (with coverage checks)
.venv/bin/python scripts/11_build_excel_model.py          # live Excel ROI model
.venv/bin/python scripts/06_build_case_pack.py            # BA Case Pack PDF (needs Google Chrome)
.venv/bin/python scripts/12_export_docs_pdf.py            # all documents as PDF
```

## Repository layout

```
data/raw/              BPI 2017 XES (gitignored; fetched by script 01)
data/processed/        tables and outputs: profile/, mining/, kpi/, evidence/, options/, benefits/, delivery/
data/assumptions/      simulated cost and benefit inputs, option estimates and scores (CSV)
scripts/               numbered pipeline 01–12 + shared modules (lo_common.py, delivery_backlog.py)
docs/                  BA documents 01–13 and the assumptions log (Markdown); charts in docs/img/
diagrams/              draw.io sources; png/ previews
jira/                  backlog_import.csv and import guide
powerbi/               data model CSVs, DAX measures, build guide
excel/                 benefits_model.xlsx
deliverables/          BA_Case_Pack.pdf; docs_pdf/
```
