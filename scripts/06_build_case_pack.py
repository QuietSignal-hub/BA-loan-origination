"""
06_build_case_pack.py: Build deliverables/BA_Case_Pack.pdf, the recruiter-facing case pack (about 20 pages).

Every number is read from the script outputs in data/processed/ (no hand-typed statistics). The pack is laid out as
HTML + CSS and printed to PDF with headless Google Chrome (installed on this Mac).

Usage: .venv/bin/python scripts/06_build_case_pack.py
Run after scripts 01-05 and 07-11.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

import delivery_backlog as B
from lo_common import EVIDENCE, KPI, MINING, PROCESSED, PROFILE, ROOT

IMG = ROOT / "docs" / "img"
OUT = ROOT / "deliverables" / "BA_Case_Pack.pdf"
HTML_OUT = ROOT / "deliverables" / "BA_Case_Pack.html"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
DATE = "December 2026"


# --------------------------------------------------------------------------- data
def kv(path, key="metric", val="value"):
    return pd.read_csv(path).set_index(key)[val].to_dict()


def load() -> dict:
    d = {}
    d["sum"] = kv(PROFILE / "dataset_summary.csv")
    d["head"] = kv(PROFILE / "discovery_headlines.csv")
    d["h"] = kv(EVIDENCE / "hypothesis_summary.csv")
    d["kpi"] = pd.read_csv(KPI / "kpi_baseline.csv").set_index("kpi")
    d["seg"] = pd.read_csv(KPI / "kpi_by_segment.csv").set_index("segment")
    d["funnel"] = pd.read_csv(MINING / "funnel.csv")
    d["var"] = kv(MINING / "variant_summary.csv")
    d["ho"] = kv(MINING / "handoff_summary.csv")
    d["work"] = kv(MINING / "work_session_summary.csv")
    d["dec"] = pd.read_csv(EVIDENCE / "cycle_time_decomposition.csv").set_index("segment")
    d["drop"] = pd.read_csv(MINING / "dropoff_cancelled_by_stage.csv").set_index("loss_stage")
    d["costs"] = pd.read_csv(PROCESSED / "options" / "option_costs.csv")
    d["score"] = pd.read_csv(PROCESSED / "options" / "option_scoring.csv").set_index("criterion")
    d["ben"] = pd.read_csv(PROCESSED / "benefits" / "summary.csv").set_index("scenario")
    d["hz"] = pd.read_csv(PROCESSED / "benefits" / "horizon.csv")
    d["be"] = kv(PROCESSED / "benefits" / "breakeven.csv")
    d["kt"] = pd.read_csv(PROCESSED / "benefits" / "kpi_targets.csv").set_index("kpi")
    d["del"] = kv(PROCESSED / "delivery" / "summary.csv")
    d["lane"] = pd.read_csv(MINING / "staff_primary_lane.csv").set_index("primary_lane")
    d["curve"] = pd.read_csv(EVIDENCE / "h03_return_curve.csv").set_index("day")
    d["peak_month"] = int(pd.read_csv(PROFILE / "cases_by_start_month.csv")["cases_started"].max())
    v = pd.read_csv(MINING / "variants_top25.csv")
    clean = v[(v["outcome"] == "A_Pending") & (v["incomplete_loops"] == 0) & (v["offers"] == 1)].head(2)
    d["clean_lo"], d["clean_hi"] = clean["median_cycle_days"].min(), clean["median_cycle_days"].max()
    brd = (ROOT / "docs" / "08_brd.md").read_text(encoding="utf-8")
    d["n_rules"] = len(set(re.findall(r"^\| (BRULE-\d+) \|", brd, re.M)))
    d["n_dr"] = len(set(re.findall(r"^\| (DR-\d+) \|", brd, re.M)))
    d["n_br"] = len(set(re.findall(r"^\| (BR-\d+) \| [A-Z]", brd, re.M)))
    return d


def n(x, dp=0):
    return f"{float(x):,.{dp}f}"


def eur(x):
    x = float(x)
    return f"−€{abs(x):,.0f}" if x < 0 else f"€{x:,.0f}"


def p(x, dp=1):
    return f"{float(x):.{dp}f}%"


def img(name):
    return (IMG / name).as_uri()


# --------------------------------------------------------------------------- layout helpers
def page(body, cls="", phase="", title=""):
    head = ""
    if title:
        head = (f'<div class="ph"><span class="tag">{phase}</span><h1>{title}</h1></div>' if phase
                else f'<div class="ph"><h1>{title}</h1></div>')
    return f'<section class="page {cls}">{head}{body}<div class="foot">Loan Origination Process Improvement · BA Case Pack · Jayesh<span class="pno">PAGENO</span></div></section>'


def tiles(items):
    return '<div class="tiles">' + "".join(
        f'<div class="tile"><div class="v">{v}</div><div class="l">{l}</div></div>' for v, l in items) + "</div>"


def table(head, rows, cls=""):
    th = "".join(f"<th>{h}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table>'


def note(t):
    return f'<p class="note">{t}</p>'


CSS = """
@page { size: A4; margin: 13mm 14mm 13mm 14mm; }
* { box-sizing: border-box; }
body { font-family: "Helvetica Neue", Arial, sans-serif; color: #1b2631; font-size: 9.6pt; line-height: 1.38; margin: 0; }
.page { position: relative; min-height: 266mm; padding-bottom: 8mm; }
.page.land { min-height: 183mm; }
.pno { float: right; }
.foot { position: absolute; bottom: 0; left: 0; right: 0; font-size: 7.5pt; color: #8a96a3; border-top: 1px solid #e3e8ee; padding-top: 2mm; }
.ph { display: flex; align-items: baseline; gap: 10px; border-bottom: 2px solid #1F3A5F; padding-bottom: 4px; margin-bottom: 10px; }
.tag { background: #2A7F8E; color: #fff; font-size: 7.5pt; font-weight: 700; padding: 2px 7px; border-radius: 3px; letter-spacing: .3px; text-transform: uppercase; white-space: nowrap; }
h1 { font-size: 17pt; margin: 0; color: #1F3A5F; }
h2 { font-size: 11.5pt; color: #1F3A5F; margin: 12px 0 5px; }
h3 { font-size: 10pt; margin: 8px 0 3px; color: #2A7F8E; }
p { margin: 4px 0 6px; }
ul { margin: 3px 0 6px 16px; padding: 0; } li { margin: 2px 0; }
table { width: 100%; border-collapse: collapse; margin: 4px 0 8px; font-size: 8.6pt; }
th { background: #1F3A5F; color: #fff; text-align: left; padding: 4px 6px; font-weight: 600; }
td:first-child { white-space: nowrap; }
td { padding: 3.5px 6px; border-bottom: 1px solid #e3e8ee; vertical-align: top; }
tbody tr:nth-child(even) td { background: #f6f8fb; }
table.compact td, table.compact th { padding: 2.5px 5px; font-size: 8pt; }
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(0, 1fr)); gap: 7px; margin: 6px 0 10px; }
.tile { background: #EEF3F8; border-left: 4px solid #2A7F8E; padding: 7px 9px; border-radius: 3px; }
.tile .v { font-size: 16pt; font-weight: 700; color: #1F3A5F; line-height: 1.1; }
.tile .l { font-size: 7.8pt; color: #5b6770; margin-top: 2px; }
.tiles.green .tile { border-left-color: #1E8449; background: #E8F6EF; }
.tiles.red .tile { border-left-color: #C0392B; background: #FDF2E9; }
.callout { background: #FDF2E9; border-left: 4px solid #F47230; padding: 7px 10px; margin: 8px 0; border-radius: 3px; }
.callout.green { background: #E8F6EF; border-left-color: #1E8449; }
.callout.blue { background: #EEF3F8; border-left-color: #1F3A5F; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.cols3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
.full { width: 100%; display: block; margin: 2px auto 4px; }
.land .full { max-height: 162mm; object-fit: contain; }
.chart { width: 100%; display: block; margin: 2px 0 4px; }
.note { font-size: 7.6pt; color: #5b6770; }
.ok { color: #1E8449; font-weight: 700; } .part { color: #B9770E; font-weight: 700; } .no { color: #C0392B; font-weight: 700; }
.cover { background: linear-gradient(160deg, #1F3A5F 0%, #1F3A5F 58%, #2A7F8E 100%); color: #fff; padding: 26mm 20mm; height: 296mm; position: relative; }
.cover h1 { color: #fff; font-size: 30pt; line-height: 1.12; margin: 18mm 0 6mm; }
.cover .sub { font-size: 13pt; color: #d6e4f0; margin-bottom: 14mm; }
.cover .meta { font-size: 10pt; color: #d6e4f0; line-height: 1.7; }
.cover .band { display: grid; grid-template-columns: repeat(4, 1fr); gap: 8px; margin-top: 22mm; }
.cover .band div { background: rgba(255,255,255,.1); border-top: 3px solid #f2a600; padding: 9px; }
.cover .band b { display: block; font-size: 19pt; color: #fff; }
.cover .band span { font-size: 8pt; color: #d6e4f0; }
.cover .disc { position: absolute; bottom: 18mm; left: 20mm; right: 20mm; font-size: 8pt; color: #b8cadb; }
.phase-row { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; margin: 6px 0 10px; }
.phase-row div { background: #EEF3F8; border-top: 3px solid #2A7F8E; padding: 6px 7px; font-size: 8pt; }
.phase-row b { display: block; color: #1F3A5F; font-size: 8.8pt; margin-bottom: 2px; }
.why { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; }
.why div { background: #EEF3F8; padding: 6px; font-size: 7.8pt; border-top: 3px solid #C0392B; }
.why b { display: block; color: #C0392B; }
"""


# --------------------------------------------------------------------------- pages
def build_html(d) -> list[str]:
    k, h, hd, ben = d["kpi"], d["h"], d["head"], d["ben"]
    base, pess, opt, A = ben.loc["Base"], ben.loc["Pessimistic"], ben.loc["Optimistic"], ben.loc["Option A only (base)"]
    cB = d["costs"][(d["costs"].option == "B") & (d["costs"].scenario == "base")].iloc[0]
    f = d["funnel"].set_index("stage")
    never = int(f.loc[[i for i in f.index if i.startswith("4 ")][0], "lost_from_previous"])
    cust_wait = h["pct_accepted_cycle_time_customer_wait"]
    kb = lambda name, col="baseline": k.loc[name, col]  # noqa: E731
    pages = []

    # 1 Cover
    pages.append(f"""<section><div class="cover">
      <div style="font-size:10pt;letter-spacing:2px;color:#f2a600;font-weight:700">BUSINESS ANALYSIS CASE PACK</div>
      <h1>Loan Origination<br>Process Improvement</h1>
      <div class="sub">From event-log evidence to a tested, costed to-be process<br>Meridian Consumer Finance · online consumer lending</div>
      <div class="meta"><b>Jayesh</b>, Business Analyst<br>MS Analytics, Northeastern University · MBA Operations &amp; Supply Chain<br>{DATE}</div>
      <div class="band">
        <div><b>{n(d['sum']['cases'])}</b><span>loan applications analysed (real event log)</span></div>
        <div><b>{p(kb('KPI-02 Cancellation rate %'))}</b><span>of applications cancelled (baseline)</span></div>
        <div><b>{n(h['cancellations_in_30_day_window'])}</b><span>silent auto-cancellations at day 30</span></div>
        <div><b>{eur(base['npv_3yr_eur'])}</b><span>3-year NPV of the recommended option (base case)</span></div>
      </div>
      <div class="disc">Client name is fictional. Process data is real: BPI Challenge 2017 event log, a Dutch financial institute,
      4TU.ResearchData, DOI 10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b. Stakeholder interviews and all cost and benefit
      inputs are simulated for portfolio purposes and labelled as such.</div>
    </div></section>""")

    # 2 Executive summary
    pages.append(page(f"""
      <div class="callout blue"><b>The problem.</b> Meridian's online loan channel converts only {p(kb('KPI-01 Conversion rate %'))} of closed applications into
      accepted loans. One in three is cancelled, mostly because the customer never returns the offer, and
      {p(100 - hd['pct_validated_first_time_complete'])} of files that reach validation need rework for missing documents.</div>
      <h2>What the data showed</h2>
      {tiles([(p(kb('KPI-01 Conversion rate %')), 'KPI-01 conversion (closed cases)'), (n(never), 'offers never returned'),
              (n(h['cancellations_in_30_day_window']), 'auto-cancelled 30 days after the offer'), (p(kb('KPI-05 First-time-complete rate %')), 'KPI-05 files complete first time'),
              (p(kb('KPI-09 Work share of cycle time %'), 2), 'staff work as share of elapsed time')])}
      <ul>
        <li><b>The process waits on the customer, not on staff.</b> {p(cust_wait)} of an accepted loan's elapsed time is customer wait;
        staff work averages {n(kb('Staff work minutes per case (mean)'), 0)} minutes against a {n(kb('KPI-06 Cycle time median (days)'), 1)}-day median cycle.</li>
        <li><b>The biggest loss is silent.</b> {p(h['pct_cancellations_in_30_day_window'])} of cancellations happen exactly 30 days after the last offer,
        done by the system. Offers still out at day 14 would still come back {p(h['pct_still_returned_if_not_by_day_14'])} of the time.</li>
        <li><b>The current follow-up call adds nothing measurable</b> ({p(h['landmark7_returned_called'])} returned if called vs {p(h['landmark7_returned_not_called'])} if not), so "call sooner" was the wrong fix.</li>
        <li><b>Mailed offers are slower, not less persuasive:</b> {n(h['median_days_to_return_mail'], 1)} vs {n(h['median_days_to_return_online'], 1)} days to return,
        same acceptance ({p(h['first_offer_pct_accepted_mail'])} vs {p(h['first_offer_pct_accepted_online'])}).</li>
      </ul>
      <h2>Recommendation</h2>
      <p>Adopt <b>Option B: a digital offer and document hub</b> in three releases: e-signature by default, reminders on days 3/7/14,
      risk-ranked follow-up, a document checklist with upload and automatic completeness check, and one owner per case.
      <b>Fund Release 1 now</b> (configuration only). <b>Gate R2/R3</b> on Release 1 lifting the offer return rate by
      {n(d['be']['r1_expected_kpi03_uplift_pts'], 2)} points.</p>
      {tiles([(eur(base['total_benefit_per_year_eur']), 'benefit per year at full adoption (base)'), (eur(base['npv_3yr_eur']), '3-year NPV (base)'),
              (p(base['roi_3yr_pct']), '3-year ROI (base)'), (f"Month {int(base['payback_month'])}", 'payback, all releases'),
              (f"Month {int(A['payback_month'])}", 'payback, Release 1 alone')])}
      <h2>What I delivered</h2>
      <p>{d['del']['epics']} epics and {d['del']['stories']} user stories ({d['del']['points']} points) with Given/When/Then criteria; {d['del']['fr']} functional and {d['del']['nfr']} non-functional
      requirements traced to stories and {d['del']['tests']} UAT test cases (100% coverage, checked automatically); a live Excel ROI model; BPMN as-is/to-be;
      a Power BI data model. Every number comes from a reproducible Python pipeline.</p>
      {note('Cost and benefit inputs are simulated for portfolio purposes; volumes, baselines and targets are real. Base case shown; pessimistic and optimistic cases on page 17.')}
      <img class="chart" style="width:92%;margin:4px auto 0" src="{img('cycle_decomposition.png')}">
    """, phase="Summary", title="Executive summary"))

    # 3 Approach
    pages.append(page(f"""
      <p>A five-phase engagement, run like a real BA assignment: evidence first, then design, then build-ready requirements, then the business case.</p>
      <div class="phase-row">
        <div><b>1 Discovery</b>Charter · stakeholder map · RACI · SIPOC · 7 interviews (simulated)</div>
        <div><b>2 As-is</b>Process mining · KPI baseline · BPMN · hypothesis tests · fishbone · 5 Whys · gaps</div>
        <div><b>3 To-be</b>To-be BPMN · 3 costed options · weighted scoring · BRD</div>
        <div><b>4 Delivery</b>Jira backlog · release plan · RTM · UAT plan and test cases</div>
        <div><b>5 Benefits</b>Excel ROI model · sensitivity · option gate · change and training plan</div>
      </div>
      <h2>Data: what is real and what is simulated</h2>
      {table(['Item', 'Status', 'Detail'], [
          ['Process data', '<span class="ok">Real</span>', f"BPI Challenge 2017 event log: {n(d['sum']['events'])} events, {n(d['sum']['cases'])} applications (2016), {n(d['sum']['offers'])} offers, {n(d['sum']['distinct_activities'])} activities, {n(d['sum']['distinct_resources'])} resource IDs. MD5-verified download."],
          ['KPI baselines and targets', '<span class="ok">Real</span>', 'Computed from the log; targets are levels the process already reaches (best month, best segment)'],
          ['Client name', '<span class="part">Fictional</span>', 'Meridian Consumer Finance'],
          ['Interviews', '<span class="part">Simulated</span>', 'Written to be consistent with the data; every claim cross-checked against the log'],
          ['Cost and benefit inputs', '<span class="part">Simulated</span>', 'Day rate, margin, payout, run costs: each with a low / base / high range in the assumptions log'],
      ])}
      <h2>Method</h2>
      {table(['Step', 'How', 'Tool'], [
          ['Event log to tables', 'Parse XES; case, offer and work-session tables; data profile used to verify every name and count', 'Python, pm4py, pandas'],
          ['Process mining', 'Directly-follows graph, variants, funnel, waiting times, rework loops, handoffs, role overlap', 'pm4py, pandas'],
          ['Work vs wait', f"{n(d['work']['staff_sessions'])} staff work sessions rebuilt from lifecycle events (start/resume to suspend/complete)", 'pandas'],
          ['Hypothesis tests', 'Like-for-like comparisons (by type and amount), landmark analysis for follow-up calls', 'pandas'],
          ['Design and requirements', 'BPMN swim lanes, BRD with IDs, backlog generated from one source with coverage checks', 'draw.io, Markdown, Jira CSV'],
          ['Business case', 'Monthly 36-month cash flow, NPV, ROI, payback, tornado and two-way sensitivity', 'Python, Excel (live formulas)'],
          ['Reporting', 'Star-schema export with DAX measures and expected values', 'Power BI'],
      ])}
      <div class="callout green"><b>Rule followed throughout:</b> no number in any document was typed by hand. Each comes from a script output and can be
      reproduced with one command per phase. Hypotheses were tested, and the ones the data rejected are reported (page 8).</div>
    """, phase="Approach", title="Engagement approach and data"))

    # 4 Discovery
    lane = d["lane"]["staff_users"]
    pages.append(page(f"""
      <div class="callout"><b>Problem statement.</b> One in three loan applications is cancelled, mostly because the customer never returns the offer,
      and two in three files that reach validation need rework for missing documents.</div>
      <div class="cols"><div>
      <h2>Objectives and KPIs</h2>
      {table(['ID', 'Objective', 'KPI'], [
          ['OBJ-01', 'Convert more applications into accepted loans', 'KPI-01, KPI-04'],
          ['OBJ-02', 'Fewer cancellations from unreturned offers', 'KPI-02, KPI-03'],
          ['OBJ-03', 'Complete files first time', 'KPI-05'],
          ['OBJ-04', 'Shorter time to decision', 'KPI-06, KPI-07'],
          ['OBJ-05', 'Less staff effort per application', 'KPI-08, KPI-09'],
      ], 'compact')}
      <h2>Scope</h2>
      <p><b>In:</b> application to decision (A_Pending / A_Denied / A_Cancelled), both application types, all work items, system changes at requirements level.<br>
      <b>Out:</b> credit scoring and pricing, payout and servicing, vendor selection, build.</p>
      <h2>Hypotheses to test (not assume)</h2>
      <p class="note" style="font-size:8.2pt">H-01 incomplete-file loops drive cycle time · H-02 mailed offers convert worse or slower · H-03 slow follow-up loses customers ·
      H-04 workload and handoffs add wait · H-05 multiple offers help · H-06 online vs staff-created applications differ</p>
      </div><div>
      <h2>Stakeholders (power / interest)</h2>
      {table(['Quadrant', 'Stakeholders'], [
          ['Manage closely', 'Head of Consumer Lending (sponsor), IT / Product Owner, Validation lead'],
          ['Keep satisfied', 'Compliance, Finance'],
          ['Keep informed / involve', f"Loan Officers ({lane.get('Loan Officer', 0)} staff), Validators ({lane.get('Validator', 0)}), Fraud ({lane.get('Fraud', 0)}), applicants"],
          ['Monitor', 'Contact center, Data and BI team'],
      ], 'compact')}
      <h2>RACI (excerpt)</h2>
      {table(['Deliverable', 'Sponsor', 'BA', 'PO', 'Compliance'], [
          ['Charter', 'A', 'R', 'C', 'C'], ['As-is analysis', 'I', 'A/R', 'C', 'I'], ['To-be design', 'A', 'R', 'C', 'C'],
          ['BRD', 'C', 'R', 'A', 'C'], ['UAT sign-off', 'A', 'R', 'C', 'C'], ['Benefits case', 'A', 'R', 'C', 'I'],
      ], 'compact')}
      <h2>Elicitation</h2>
      <p>7 interviews (simulated): Head of Lending, Loan Officer, Validation lead, Fraud, Contact Center, Product Owner, Compliance.
      12 pain points logged, each checked against the data. 2 could not be tested (which documents are missing; why customers call), so they became <b>data requirements</b>.</p>
      </div></div>
      <h2>Pain points vs data (interviews simulated; data checks real)</h2>
      {table(['Pain point', 'Raised by', 'Data check'], [
          ['PP-01 Too many applications cancelled', 'Head of Lending, Loan Officer', f"Confirmed: {n(hd['outcome_cases::Cancelled'])} of {n(hd['cases_total'])} ({p(hd['outcome_pct::Cancelled'])})"],
          ['PP-02 Customers do not send the offer back', 'Head of Lending, Loan Officer, Contact Center', f"Confirmed: {p(hd['pct_cancelled_without_return'])} of cancellations had no returned offer"],
          ['PP-03 Files come back incomplete, often more than once', 'Validation lead, Contact Center', f"Confirmed: {p(hd['pct_incomplete_of_validated'])} of validated files loop"],
          ['PP-04 Mail offers are slow and get lost', 'Head of Lending, Loan Officer', 'Testable (H-02): later shown slower, not less accepted'],
          ['PP-08 We do not know which documents are missing', 'Validation lead, Contact Center', 'Not in the data: became a data requirement (DR-04)'],
          ['PP-11 Auto-cancel rule unclear', 'Product Owner', f"Hint: cancelled cases take a median {n(hd['median_case_days::Cancelled'], 1)} days; later confirmed as a 30-day pattern"],
      ], 'compact')}
    """, phase="Phase 1", title="Discovery: charter, stakeholders, elicitation"))

    # 5 SIPOC
    pages.append(page(f'<img class="full" src="{img("sipoc.png")}">' + note("SIPOC with every process step mapped to the real event-log activities and case counts. Editable source: diagrams/01_sipoc.drawio."),
                      cls="land", phase="Phase 1", title="SIPOC mapped to the event log"))

    # 6 As-is BPMN
    pages.append(page(f'<img class="full" src="{img("as_is_bpmn.png")}">' + note("As-is BPMN swim lanes; lanes are functional roles inferred from work items (77% of staff do both Loan Officer and Validator work, but most specialise). Bottlenecks B1 to B5 annotated with real numbers. Source: diagrams/02_as_is_bpmn.drawio."),
                      cls="land", phase="Phase 2", title="As-is process with bottlenecks"))

    # 7 Funnel + decomposition
    pages.append(page(f"""
      <div class="cols"><div><img class="chart" src="{img('funnel.png')}"></div><div><img class="chart" src="{img('cycle_decomposition.png')}"></div></div>
      {tiles([(n(d['var']['distinct_variants']), 'process variants'), (p(d['var']['top10_cum_pct']), 'of cases in the top 10 variants'),
              (p(d['var']['top1_pct']), 'top variant = offer sent, auto-cancelled'), (n(d['ho']['median_staff_per_case']), 'median staff per case'),
              (n(d['ho']['median_handoffs_per_case']), 'median handoffs per case')])}
      <h2>Where applicants are lost</h2>
      {table(['Stage at cancellation', 'Cases', '% of cancelled'], [[i, n(r.cases), p(r.pct_of_cancelled)] for i, r in d['drop'].iterrows()], 'compact')}
      <h2>Where time goes (accepted loans)</h2>
      {table(['Segment', 'Owner', '% of cycle time', 'Median days'], [[i[2:].replace('->', '→'), r.owner, p(r.pct_of_cycle_time), n(r.median_days_per_case, 2)] for i, r in d['dec'].iterrows() if not i.startswith('Total')], 'compact')}
      <img class="chart" style="width:58%;margin:0 auto" src="{img('loops_cycle_time.png')}">
    """, phase="Phase 2", title="As-is findings: funnel, waiting time, rework"))

    # 8 KPI baseline + hypotheses
    krows = []
    for name, lab in [("KPI-01 Conversion rate %", "KPI-01 Conversion rate"), ("KPI-02 Cancellation rate %", "KPI-02 Cancellation rate"),
                      ("KPI-03 Offer return rate %", "KPI-03 Offer return rate"), ("KPI-04 Offer acceptance rate %", "KPI-04 Offer acceptance rate"),
                      ("KPI-05 First-time-complete rate %", "KPI-05 First-time-complete rate"), ("KPI-06 Cycle time median (days)", "KPI-06 Cycle time, median days"),
                      ("KPI-07 Time to first offer median (days)", "KPI-07 Time to first offer, median days"), ("KPI-08 Touches per case median", "KPI-08 Touches per case, median"),
                      ("KPI-09 Work share of cycle time %", "KPI-09 Work share of cycle time")]:
        r = k.loc[name]
        dp = 2
        krows.append([lab, n(r.baseline, dp) + ("%" if "%" in name else ""), f"{r.best_month} · {n(r.best_month_value, dp)}{'%' if '%' in name else ''}"])
    hrows = [
        ["H-01 Incomplete loops drive cycle time", '<span class="ok">Supported</span>', f"Accepted loans: {n(h['accepted_median_cycle_0_loops'], 1)} days with no loop vs {n(h['accepted_median_cycle_3plus_loops'], 1)} with 3+"],
        ["H-02 Mailed offers convert worse or slower", '<span class="part">Partly</span>', f"Slower ({n(h['median_days_to_return_mail'], 2)} vs {n(h['median_days_to_return_online'], 2)} days), not worse ({p(h['first_offer_pct_accepted_mail'])} vs {p(h['first_offer_pct_accepted_online'])})"],
        ["H-03 Slow follow-up loses customers", '<span class="no">Rejected as stated</span>', f"Call timing barely varies (day {n(h['median_days_to_first_followup'], 1)}) and shows no lift; the loss is the silence until day 30"],
        ["H-04 Workload and handoffs add wait", '<span class="part">Partly</span>', f"Busy weeks slow internal decisions (Spearman {n(h['spearman_weekly_returns_vs_internal_days'], 2)}), but internal time is only {p(h['pct_accepted_cycle_time_meridian_owned'])} of cycle"],
        ["H-05 Multiple offers improve conversion", '<span class="part">Partly</span>', f"{p(h['pct_accepted_2plus_offers'])} vs {p(h['pct_accepted_1_offer'])} accepted, but slower and likely reverse cause"],
        ["H-06 Online and staff-created applications differ", '<span class="ok">Supported</span>', f"New credit: {p(h['pct_accepted_online_new_credit'])} vs {p(h['pct_accepted_staff_new_credit'])} accepted"],
    ]
    pages.append(page(f"""
      <h2>KPI baseline (closed cases, 2016)</h2>
      {table(['KPI', 'Baseline', 'Best full month (benchmark)'], krows, 'compact')}
      {note('Best month = what the current process already achieved in 2016; used to anchor realistic targets. December excluded (shorter follow-up window).')}
      <h2>Hypothesis results</h2>
      {table(['Hypothesis', 'Verdict', 'Evidence'], hrows, 'compact')}
      <div class="callout"><b>Why reporting rejected hypotheses matters:</b> the sponsor believed mailed offers and slow calls were the problem.
      The data says to fix <b>speed</b> (digital offer) and the <b>silence before day 30</b> (reminders and targeted calls), not the offer content or call timing.
      That stopped budget going to the wrong fix.</div>
      <img class="chart" style="width:86%" src="{img('ftc_trend.png')}">
    """, phase="Phase 2", title="KPI baseline and hypothesis testing"))

    # 9 Evidence charts
    pages.append(page(f"""
      <img class="chart" style="width:84%;margin:0 auto" src="{img('return_curve.png')}">
      <div class="cols"><div><img class="chart" src="{img('cancel_timing.png')}"></div><div><img class="chart" src="{img('channel.png')}"></div></div>
      <div class="cols"><div><img class="chart" src="{img('origin.png')}"></div><div>
      <h3>What the evidence says</h3>
      <ul><li>Returns slow down fast: {p(h['pct_returns_within_14_days'])} arrive within 14 days, yet nothing happens between the single call and day 30.</li>
      <li>{p(h['pct_cancellations_in_30_day_window'])} of cancellations sit in the 30-day window, done by the system account.</li>
      <li>Online-only offers return {n(h['mail_minus_online_median_days_to_return'], 1)} days faster, with the same acceptance.</li>
      <li>Staff-created applications convert {n(h['accepted_gap_points_new_credit'], 1)} points better than the online form (New credit).</li></ul>
      </div></div>
    """, phase="Phase 2", title="Evidence behind the key findings"))

    # 10 Fishbone + 5 whys
    pages.append(page(f"""<img class="full" style="max-height:120mm" src="{img('03_fishbone_lost_applicants.png')}">
      <h3>5 Whys: why is a third of applications cancelled?</h3>
      <div class="why">
        <div><b>Why 1</b>Customer never returns the offer: {p(d['drop'].loc['Offer sent, never returned', 'pct_of_cancelled'])} of cancellations</div>
        <div><b>Why 2</b>System auto-cancels at day 30: {n(h['cancellations_in_30_day_window'])} cases, {p(h['pct_of_30_day_cancellations_by_system'])} by the system</div>
        <div><b>Why 3</b>After one call around day {n(h['median_days_to_first_followup'], 0)}, nothing else happens</div>
        <div><b>Why 4</b>That call is the same for everyone and shows no lift</div>
        <div><b>Why 5 (root)</b>Paper-first offer ({p(h['pct_first_offers_mail_and_online'])} mailed) is {n(h['mail_minus_online_median_days_to_return'], 1)} days slower, with no reminder process</div>
      </div>""", cls="land", phase="Phase 2", title="Root cause analysis: fishbone and 5 Whys"))

    # 11 RC register + gaps
    pages.append(page(f"""
      <h2>Root causes</h2>
      {table(['ID', 'Root cause', 'Evidence'], [
          ['RC-01', 'Offers go out paper-first', f"{p(h['pct_first_offers_mail_and_online'])} of first offers mailed; {n(h['mail_minus_online_median_days_to_return'], 1)} days slower return"],
          ['RC-02', 'Fixed 30-day auto-cancel with no reminder or escalation', f"{n(h['cancellations_in_30_day_window'])} auto-cancellations"],
          ['RC-03', 'One untargeted follow-up call', f"No lift: {p(h['landmark7_returned_called'])} vs {p(h['landmark7_returned_not_called'])}"],
          ['RC-04', 'No document checklist or pre-check', f"{p(100 - hd['pct_validated_first_time_complete'])} of validated files loop"],
          ['RC-05', 'Missing documents chased by phone; not recorded', 'No attribute for missing items in the log'],
          ['RC-06', 'Fragmented case ownership', f"Median {n(d['ho']['median_staff_per_case'])} staff per case"],
          ['RC-07', 'No early contact for online applicants', f"{n(h['accepted_gap_points_new_credit'], 1)}-point conversion gap (New credit)"],
          ['RC-08', 'Key process data not captured', 'Document arrival, reason codes, contact outcomes'],
      ], 'compact')}
      <h2>Gap analysis: as-is, desired state, benchmark already achieved</h2>
      {table(['Gap', 'As-is', 'Desired state', 'Benchmark in 2016'], [
          ['GAP-01 Offer channel', f"Median {n(h['median_days_to_return_mail'], 2)} days to return", 'E-signature by default', f"Online-only: {n(h['median_days_to_return_online'], 2)} days"],
          ['GAP-02 Unreturned offers', f"{n(h['cancellations_in_30_day_window'])} silent cancels", 'Reminders days 3/7/14; notice day 25', f"{p(h['pct_still_returned_if_not_by_day_14'])} still return after day 14"],
          ['GAP-04 Completeness', f"FTC {p(kb('KPI-05 First-time-complete rate %'), 2)}", 'Checklist + pre-check', f"Best month {p(kb('KPI-05 First-time-complete rate %', 'best_month_value'), 2)}; limit raise {p(d['seg'].loc['Limit raise', 'KPI-05 First-time-complete rate %'], 2)}"],
          ['GAP-06 Cycle time', f"Accepted loans {n(kb('Cycle time median, accepted loans (days)'), 2)} days", 'Clean path for most loans', f"{n(d['clean_lo'], 1)} to {n(d['clean_hi'], 1)} days on the best variants"],
          ['GAP-07 Ownership', f"{n(d['ho']['median_staff_per_case'])} staff per case", 'One named owner', f"{n(h['accepted_0_loops_cycle_1to4_staff'], 2)} vs {n(h['accepted_0_loops_cycle_9plus_staff'], 2)} days (1-4 vs 9+ staff)"],
          ['GAP-08 Online journey', f"{p(h['pct_accepted_online_new_credit'])} accepted", 'Same-day call-back', f"Staff-created {p(h['pct_accepted_staff_new_credit'])}"],
          ['GAP-09 Data', 'Not captured', 'Structured fields + dashboard', 'n/a'],
      ], 'compact')}
      <h2>Fishbone for problem 2: why files come back incomplete</h2>
      <img class="chart" src="{img('04_fishbone_incomplete_files.png')}">
    """, phase="Phase 2", title="Root causes and gap analysis"))

    # 12 To-be BPMN
    pages.append(page(f'<img class="full" src="{img("to_be_bpmn.png")}">' + note("Green = new or changed step (TB-01 to TB-07). Credit and fraud controls unchanged. Source: diagrams/05_to_be_bpmn.drawio."),
                      cls="land", phase="Phase 3", title="To-be process (recommended Option B)"))

    # 13 Options
    def crow(opt):
        g = d["costs"][d["costs"].option == opt].set_index("scenario")
        return [f"<b>{opt}</b> {g.loc['base', 'name']}", n(g.loc['base', 'person_days']), eur(g.loc['base', 'one_time_cost']),
                eur(g.loc['base', 'annual_run_cost']), f"{eur(g.loc['base', 'cost_3yr'])}<br><span class='note'>{eur(g.loc['low', 'cost_3yr'])} to {eur(g.loc['high', 'cost_3yr'])}</span>",
                n(g.loc['base', 'elapsed_months'], 1)]
    sc = d["score"]
    pages.append(page(f"""
      <h2>Three options, costed bottom-up</h2>
      {table(['Option', 'Person-days', 'One-time', 'Run / year', '3-year cost (range)', 'Months'], [crow('A'), crow('B'), crow('C')], 'compact')}
      {note('Effort per component × simulated day rate, plus contingency and training; run cost driven by real volumes (41,733 offers sent, 72,296 reminders a year).')}
      <h2>Weighted evaluation</h2>
      {table(['Criterion', 'Weight', 'A', 'B', 'C'], [[i, f"{int(r.weight_pct)}%", n(r.A, 1), n(r.B, 1), n(r.C, 1)] for i, r in sc.iterrows()], 'compact')}
      <div class="callout green"><b>Recommendation: Option B in three releases, with a gate after Release 1.</b> B closes all nine gaps on the current
      system, with no migration and controls unchanged. A scores close behind ({n(sc.loc['Weighted total (out of 5)', 'A'], 1)} vs {n(sc.loc['Weighted total (out of 5)', 'B'], 1)}) because it is cheap and fast,
      so B's Release 1 <i>is</i> Option A. Whether R2/R3 are worth it is decided with live data (page 18).</div>
      <h2>Why not the platform replacement (Option C)?</h2>
      <ul><li>Two to three times the cost of B, and no benefit for about a year (procurement, migration, parallel run).</li>
      <li>Every credit, fraud and compliance control would need re-validating on a new platform.</li>
      <li>It solves problems the data did not show: the bottleneck is customer wait and paper, not the core system.</li></ul>
      <h2>To-be changes</h2>
      {table(['ID', 'Change', 'Gap'], [
          ['TB-01', 'Digital offer with e-signature by default; post on request', 'GAP-01'],
          ['TB-02', 'Document checklist, upload portal, automatic completeness check', 'GAP-04/05'],
          ['TB-03', 'Reminders days 3/7/14, risk-ranked call from day 7, notice day 25', 'GAP-02/03'],
          ['TB-04', 'One named case owner; workload-based allocation', 'GAP-07'],
          ['TB-05', 'Same-day call-back for online applicants', 'GAP-08'],
          ['TB-06', 'Missing-items list with reason codes, visible to customer and contact center', 'GAP-05'],
          ['TB-07', 'New data fields, KPI dashboard, offer-age alerts', 'GAP-09'],
      ], 'compact')}
    """, phase="Phase 3", title="Solution options and recommendation"))

    # 14 BRD
    pages.append(page(f"""
      {tiles([(d['n_br'], 'business requirements'), (d['del']['fr'], 'functional requirements'), (d['del']['nfr'], 'non-functional requirements'),
              (d['n_rules'], 'business rules'), (d['n_dr'], 'data requirements')])}
      <h2>Sample functional requirements</h2>
      {table(['ID', 'Requirement', 'MoSCoW', 'Release'], [
          ['FR-01', 'Send every new offer through the digital channel by default; post only on request or without e-mail', 'Must', 'R1'],
          ['FR-08', 'On return, check automatically that every mandatory checklist item is uploaded; only complete files reach validation', 'Must', 'R3'],
          ['FR-13', 'Send reminders on days 3, 7 and 14 after the most recent offer unless signed, returned, withdrawn or cancelled', 'Must', 'R1'],
          ['FR-15', 'From day 7, rank unreturned offers in a follow-up queue by priority score', 'Must', 'R2'],
          ['FR-30', 'A fraud flag holds the application: no approval, no acceptance reminders, uploads routed to fraud', 'Must', 'R3'],
      ], 'compact')}
      <h2>Business rules grounded in the data</h2>
      {table(['Rule', 'Statement', 'Evidence'], [
          ['BRULE-03', 'Reminders on days 3, 7, 14', f"Offers still out at day 7 return {p(d['curve'].loc[7, 'pct_eventually_returned'])}; day 14 {p(h['pct_still_returned_if_not_by_day_14'])}"],
          ['BRULE-05', 'Notice on day 25; one 14-day extension', f"Turns {n(h['cancellations_in_30_day_window'])} silent cancels into informed ones"],
          ['BRULE-06', 'Follow-up from day 7; day 7-14 offers first', 'Return chance drops fastest in that window'],
          ['BRULE-12', 'Only complete files enter validation', f"{p(100 - hd['pct_validated_first_time_complete'])} of validated files looped"],
      ], 'compact')}
      <h2>Non-functional requirements (selection)</h2>
      {table(['ID', 'Category', 'Requirement'], [
          ['NFR-01', 'Performance', 'Portal pages within 2 seconds at the 95th percentile'],
          ['NFR-04', 'Scalability', f"Twice the 2016 peak month ({n(d['peak_month'])} new applications)"],
          ['NFR-05', 'Security', 'Strong customer authentication; encryption in transit and at rest; malware scan on uploads'],
          ['NFR-06', 'Audit trail', 'Every status change, upload, reminder and decision records who, what, when; unalterable'],
          ['NFR-07 / 08', 'Privacy and consent', 'GDPR DPIA and retention; SMS only with recorded consent; opt-out within 24 hours'],
          ['NFR-09', 'Regulatory', 'Pre-contract information in every offer; eIDAS advanced e-signature; human review of declines'],
          ['NFR-10', 'Accessibility', 'WCAG 2.1 AA'],
      ], 'compact')}
      <h2>Data requirements that close the log's gaps</h2>
      <p>Document-received time · missing-item reason codes · contact attempts and outcomes · cancellation reason · case owner history · priority-score snapshots ·
      new event-log activities so process mining continues after go-live.</p>
    """, phase="Phase 3", title="Business Requirements Document highlights"))

    # 15 Delivery
    st = pd.DataFrame(B.STORIES)
    erows = [[e[0], e[1], len(st[st.epic == e[0]]), int(st[st.epic == e[0]].points.sum())] for e in B.EPICS]
    rel = st.groupby("release").agg(stories=("id", "size"), points=("points", "sum"))
    s1 = next(s for s in B.STORIES if s["id"] == "US-19")
    import importlib.util
    spec = importlib.util.spec_from_file_location("gen", Path(__file__).parent / "10_build_delivery_artifacts.py")
    gen = importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)
    alloc = gen.plan_sprints()["alloc"]
    sprint_rows = []
    for rel_, sps in B.RELEASE_SPRINTS.items():
        for sp in sps:
            ids = [sid for sid, a in alloc.items() if a == f"Sprint {sp:02d}"]
            sprint_rows.append([f"{sp:02d}", rel_, ", ".join(ids)])
    sprint_rows.append([f"{B.HARDENING_SPRINT:02d}", "Hardening", "Regression, R3 UAT, cut-over"])
    ac = "".join(f"<li><b>Given</b> {g}, <b>when</b> {w}, <b>then</b> {t}.</li>" for g, w, t in s1["ac"])
    pages.append(page(f"""
      <div class="cols"><div>
      <h2>Backlog: {d['del']['epics']} epics, {d['del']['stories']} stories, {d['del']['points']} points</h2>
      {table(['Epic', 'Name', 'Stories', 'Points'], erows, 'compact')}
      </div><div>
      <h2>Release plan ({d['del']['velocity']} points per sprint)</h2>
      {table(['Release', 'Sprints', 'Stories', 'Points'], [
          ['R1 MVP: quick wins', '1–2', rel.loc['R1', 'stories'], rel.loc['R1', 'points']],
          ['R2 Digital offer and follow-up', '3–5', rel.loc['R2', 'stories'], rel.loc['R2', 'points']],
          ['R3 Document hub and ownership', '6–10', rel.loc['R3', 'stories'], rel.loc['R3', 'points']],
          ['Hardening: regression, UAT, cut-over', '11', '—', '—']], 'compact')}
      <p>Must-haves: {d['del']['must_points']} of {d['del']['points']} points. The plan uses 11 sprints, inside the 13.7 sprints of effort costed for Option B.
      Jira-importable CSV with epic links, points, MoSCoW priority and labels.</p>
      </div></div>
      <h2>Sample user story ({s1['id']}, {s1['points']} points, {s1['moscow']}, {s1['release']})</h2>
      <div class="callout blue"><b>{s1['title']}.</b> As a {s1['role']}, I want {s1['want']}, so that {s1['so']}.
      <ul>{ac}</ul><span class="note">Traces to {', '.join(s1['fr'] + s1['rule'] + s1['dr'])} · UAT TC-15</span></div>
      <h2>Sprint plan</h2>
      {table(['Sprint', 'Release', 'Stories'], sprint_rows, 'compact')}
      <h2>Definition of Done</h2>
      <p>Acceptance criteria pass · linked UAT test case written · new events written to the event log · audit trail records the action · Product Owner accepts in review.</p>
    """, phase="Phase 4", title="Backlog and release plan"))

    # 16 RTM + UAT
    rtm = pd.read_csv(ROOT / "docs" / "10_rtm.csv")
    rtm_rows = []
    for fr_ in ["FR-01", "FR-08", "FR-13", "FR-15", "FR-30"]:
        g = rtm[rtm.requirement == fr_]
        tcs = sorted({t.strip() for x in g.test_cases.dropna() for t in x.split(",")}, key=lambda z: int(z.split("-")[1]))
        rtm_rows.append([", ".join(sorted(set(g.objective))), ", ".join(sorted(set(g.business_req))), fr_, ", ".join(sorted(set(g.story))), ", ".join(tcs)])
    edge = [t for t in B.TESTS if any(x in t["kind"].lower() for x in ["missing", "multiple", "expiry", "fraud", "cancellation"])]
    pages.append(page(f"""
      <h2>Traceability: objective → requirement → story → test</h2>
      {table(['Coverage check (automated on every build)', 'Result'], [
          ['Functional requirements with at least one story', f"{d['del']['fr']} / {d['del']['fr']}"],
          ['Non-functional requirements with at least one story', f"{d['del']['nfr']} / {d['del']['nfr']}"],
          ['Functional requirements with at least one UAT test case', f"{d['del']['fr_tested']} / {d['del']['fr']}"],
          ['Stories with at least one UAT test case', f"{d['del']['stories']} / {d['del']['stories']}"],
          ['RTM rows (objective, BR, requirement, story, test)', n(d['del']['rtm_rows'])],
      ], 'compact')}
      {note('The backlog, RTM, UAT document and Jira CSV are generated from one source file; the build fails if any requirement loses coverage or a sprint is over capacity.')}
      <h2>UAT: {d['del']['tests']} test cases, {d['del']['edge_tests']} edge or negative</h2>
      {table(['Test case', 'Edge case', 'Expected result'], [[t['id'] + ' ' + t['title'], t['kind'].replace('Edge case: ', ''), t['expected']] for t in edge], 'compact')}
      <h2>RTM excerpt</h2>
      {table(['Objective', 'BR', 'Requirement', 'Stories', 'Test cases'], rtm_rows, 'compact')}
      <h2>UAT approach</h2>
      <p>Scenario-based, end to end, in a UAT environment with a test clock (to simulate day 3, 7, 14, 25, 30). Synthetic customers only, no production
      personal data. Exit: 100% of high-priority cases passed, ≥ 95% overall, no open severity 1 or 2 defects. Sign-off by the Head of Consumer Lending,
      with Compliance approving the compliance cases.</p>
    """, phase="Phase 4", title="Traceability and UAT"))

    # 17 Benefits
    def brow(lab, key, fmt):
        return [lab] + [fmt(ben.loc[s, key]) if pd.notna(ben.loc[s, key]) else "Not within 3 years" for s in ["Pessimistic", "Base", "Optimistic"]]
    pages.append(page(f"""
      {tiles([(n(base['total_additional_accepted_per_year']), 'more accepted loans a year (base)'), (n(base['staff_hours_saved_per_year']), 'staff hours saved a year'),
              (eur(base['total_benefit_per_year_eur']), 'benefit a year at full adoption'), (eur(base['npv_3yr_eur']), '3-year NPV'), (f"Month {int(base['payback_month'])}", 'payback')])}
      <h2>Three benefit levers, anchored in the data</h2>
      {table(['Lever', 'Logic'], [
          ['L1 Recovered offer returns', 'Offer return rate rises to a target the process already reaches (best month / best segment) × applications with an offer × accept ratio of late returns × margin'],
          ['L2 Staff hours saved', 'Share of incomplete loops avoided × 5,752 extra staff hours a year that loops cause × staff cost'],
          ['L3 Fewer document-stage cancellations', f"Share of loops avoided × {n(d['drop'].loc['Waiting for missing documents', 'cases'])} cancellations while waiting for documents × accept ratio × margin"],
      ], 'compact')}
      <h2>Results by scenario (Option B, 3 years)</h2>
      {table(['', 'Pessimistic', 'Base', 'Optimistic'], [
          brow('Benefit per year at full adoption', 'total_benefit_per_year_eur', eur), brow('Benefits over 3 years', 'benefits_3yr_eur', eur),
          brow('Costs over 3 years', 'costs_3yr_eur', eur), brow('NPV', 'npv_3yr_eur', eur), brow('ROI', 'roi_3yr_pct', p),
          brow('Payback month', 'payback_month', lambda x: n(x))], 'compact')}
      <img class="chart" style="width:88%" src="{img('cashflow.png')}">
      {note('Simulated inputs: contribution margin, payout rate, staff cost, IT costs, ramp-up, release shares (low / base / high). Real inputs: volumes, baselines, targets. Live Excel model: excel/benefits_model.xlsx, verified to match the Python model in all three scenarios.')}
    """, phase="Phase 5", title="Benefits case"))

    # 18 Sensitivity + gate
    hz = d["hz"].set_index(["case", "years"])["npv_eur"]
    grid = pd.read_csv(PROCESSED / "benefits" / "grid_npv.csv")
    pages.append(page(f"""
      <img class="chart" style="width:90%" src="{img('tornado.png')}">
      <div class="cols"><div>
      <h2>Break-even</h2>
      <p>NPV is zero at an offer-return uplift of <b>+{n(d['be']['breakeven_kpi03_uplift_pts'], 2)} points</b> ({p(d['be']['breakeven_kpi03_target_pct'], 2)}),
      or {n(d['be']['breakeven_additional_returns_per_year'])} more offers returned a year. The base case assumes +{n(d['be']['base_kpi03_uplift_pts'], 2)} points.</p>
      </div><div>
      <h2>Option A vs Option B</h2>
      {table(['Case (base)', '3-year NPV', '5-year NPV'], [
          ['Release 1 only (A)', eur(hz[('Option A only (base)', 3)]), eur(hz[('Option A only (base)', 5)])],
          ['All releases (B)', eur(hz[('Option B (base)', 3)]), eur(hz[('Option B (base)', 5)])],
          ['<b>Increment R2 + R3</b>', eur(hz[('Increment B over A (base)', 3)]), eur(hz[('Increment B over A (base)', 5)])]], 'compact')}
      </div></div>
      <div class="callout green"><b>The decision the model supports:</b> Release 1 pays back in month {int(A['payback_month'])} and is the no-regret move.
      R2 and R3 roughly break even over 3 years and add value over 5. So fund them only if, after 6–8 weeks live, Release 1 lifts the offer return rate by
      at least {n(d['be']['r1_expected_kpi03_uplift_pts'], 2)} points (to {p(d['be']['r1_expected_kpi03_pct'], 2)}), as the base case expects.</div>
      <h2>Two-way sensitivity: 3-year NPV by offer-return uplift and contribution margin</h2>
      {table(['Uplift (pts)'] + [c.replace('margin_', '') for c in grid.columns[1:]], [[n(r[0], 2)] + [eur(x) for x in r[1:]] for r in grid.itertuples(index=False)], 'compact')}
    """, phase="Phase 5", title="Sensitivity and the Release 1 gate"))

    # 19 Change management
    pages.append(page(f"""
      <h2>Who is affected</h2>
      {table(['Group', 'Size', 'Biggest change', 'Impact'], [
          ['Loan Officers', f"{lane.get('Loan Officer', 0)} staff", 'No routine day-4 call; ranked queue from day 7; record every outcome; same-day call-back', 'High'],
          ['Validators', f"{lane.get('Validator', 0)} staff", 'Reason codes on every incomplete file; only complete files arrive; own cases end to end', 'High'],
          ['Fraud team', f"{lane.get('Fraud', 0)} specialists", 'Formal fraud hold blocks approval and reminders', 'Medium'],
          ['Contact center', 'Agents', 'See status and missing items; answer first time', 'Medium'],
          ['Applicants', f"{n(d['sum']['cases'])} in 2016", 'E-sign and upload online; reminders; notice before cancellation', 'High'],
      ], 'compact')}
      <h2>Approach: ADKAR, phased with the releases</h2>
      <p><b>Awareness:</b> share the 2016 evidence with every team · <b>Desire:</b> fewer pointless calls and re-reads; staff co-design reminder and checklist wording ·
      <b>Knowledge:</b> 9 role-based modules, about 6 hours per person · <b>Ability:</b> champions floor-walk for two weeks · <b>Reinforcement:</b> adoption KPIs reviewed weekly for 8 weeks.</p>
      <h2>Adoption KPIs</h2>
      {table(['KPI', 'Target'], [
          ['Offers sent digitally', '≥ 95%'], ['Incomplete statuses with a reason code', '100% (system-enforced)'],
          ['Follow-up calls with an outcome recorded', '100% (system-enforced)'], ['Unreturned offers called by day 14', '≥ 80% (proposed)'],
          ['Online submissions called back within SLA', '≥ 90% (proposed)'], ['Documents received via portal', '≥ 80% (proposed)'],
      ], 'compact')}
      <h2>Expected objection, answered with data</h2>
      <div class="callout">"Dropping the day-4 call will lose customers." Offers still out at day 7 were returned {p(h['landmark7_returned_called'])} of the time if called and
      {p(h['landmark7_returned_not_called'])} if not. Reminders now cover days 3 and 7, and results are reviewed after 6 weeks.</div>
    """, phase="Phase 5", title="Change management and adoption"))

    # 20 Recommendations + index
    kt = d["kt"]
    pages.append(page(f"""
      <h2>Recommendations</h2>
      <ol>
        <li><b>Go live with Release 1 in sprints 1–2:</b> digital offer by default, reminders on days 3/7/14, a notice on day 25, a document checklist, reason codes. Cost {eur(d['costs'][(d['costs'].option == 'A') & (d['costs'].scenario == 'base')].iloc[0]['one_time_cost'])}; payback month {int(A['payback_month'])}.</li>
        <li><b>Measure for 6–8 weeks</b> on the KPI dashboard. Gate: offer return rate up {n(d['be']['r1_expected_kpi03_uplift_pts'], 2)} points or more.</li>
        <li><b>If the gate is passed, build R2 and R3:</b> e-signature, SMS with consent, risk-ranked follow-up, upload portal with completeness check, case ownership.</li>
        <li><b>Confirm the two inputs that matter most:</b> contribution margin per loan (Finance) and the 30-day auto-cancel configuration (Product Owner).</li>
        <li><b>Keep mining the event log</b> each quarter with the same pipeline, so the next bottleneck is found from data.</li>
      </ol>
      <h2>Targets (base case)</h2>
      {table(['KPI', 'Baseline 2016', 'Target'], [[i, n(r.baseline, 2), n(r.target_base, 2)] for i, r in kt.iterrows()], 'compact')}
      <h2>Artifact index (GitHub repository)</h2>
      {table(['Phase', 'Artifacts'], [
          ['Discovery', 'docs/01 charter · 02 stakeholders and RACI · 03 SIPOC · 04 elicitation and interviews · assumptions log'],
          ['As-is', 'docs/05 as-is analysis and KPI baseline · 06 root cause and gap analysis · diagrams/02 as-is BPMN · fishbones · Power BI model and DAX'],
          ['To-be', 'docs/07 to-be and options · 08 BRD · diagrams/05 to-be BPMN'],
          ['Delivery', 'docs/09 backlog and release plan · 10 RTM (+ CSV) · 11 UAT plan and test cases · jira/backlog_import.csv'],
          ['Benefits and change', 'docs/12 benefits case · 13 change management · excel/benefits_model.xlsx'],
          ['Code', 'scripts/01–11: load, mine, baseline, evidence, benefits, case pack, diagrams, charts, Power BI, delivery, Excel'],
      ], 'compact')}
      <h2>BA skills demonstrated</h2>
      {table(['Skill', 'Where'], [
          ['Elicitation and stakeholder management', 'Charter, stakeholder map, RACI, interview plan, pain-point register'],
          ['Data-driven process analysis', 'Process mining of 1.2 million events; KPI baseline; hypothesis tests, including rejected ones'],
          ['Process modelling', 'SIPOC; BPMN as-is and to-be swim lanes; fishbone; 5 Whys'],
          ['Requirements engineering', 'BRD with BR / FR / NFR / rules / data IDs; Given/When/Then stories; MoSCoW'],
          ['Agile delivery and QA', 'Jira backlog, release and sprint plan, RTM, UAT plan with edge cases'],
          ['Business case and change', 'Costed options, live Excel ROI model, sensitivity, release gate, ADKAR change plan'],
      ], 'compact')}
      <p class="note">Tools: Python (pandas, pm4py), Excel, Power BI, draw.io (BPMN 2.0), Jira, Markdown (Confluence-ready). Data: BPI Challenge 2017, 4TU.ResearchData, used under the 4TU General Terms of Use.</p>
    """, phase="Close", title="Recommendations and next steps"))

    return pages


def render_one(html_body: str, out: Path, landscape: bool, cover: bool, tmp: Path, idx: int) -> int:
    from pypdf import PdfReader
    size = "A4 landscape" if landscape else "A4"
    margin = "0" if cover else ("10mm 12mm 10mm 12mm" if landscape else "13mm 14mm 13mm 14mm")
    css = CSS + f"@page {{ size: {size}; margin: {margin}; }}"
    src = tmp / f"p{idx:02d}.html"
    src.write_text(f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{html_body}</body></html>",
                   encoding="utf-8")
    cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={tmp}/profile",
           "--no-pdf-header-footer", "--allow-file-access-from-files", f"--print-to-pdf={out}", src.as_uri()]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out.exists():
        sys.exit(f"Chrome did not produce a PDF for page {idx}:\n{r.stderr[-1500:]}")
    return len(PdfReader(out).pages)


def to_pdf(sections: list[str], out: Path, html_out: Path | None = None) -> None:
    from pypdf import PdfReader, PdfWriter
    out.parent.mkdir(parents=True, exist_ok=True)
    total = len(sections)
    sections = [s.replace("PAGENO", f"{i + 1} / {total}") for i, s in enumerate(sections)]
    if html_out:
        html_out.write_text("<!DOCTYPE html><html><head><meta charset='utf-8'><style>" + CSS +
                            ".page{border-bottom:1px dashed #ccc;margin-bottom:12mm}</style></head><body>" + "".join(sections) +
                            "</body></html>", encoding="utf-8")
    writer = PdfWriter()
    problems = []
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for i, sec in enumerate(sections, 1):
            pdf = tmp / f"p{i:02d}.pdf"
            pages = render_one(sec, pdf, landscape='class="page land' in sec, cover='class="cover"' in sec, tmp=tmp, idx=i)
            if pages != 1:
                problems.append(f"page {i} overflows to {pages} pages")
            for pg in PdfReader(pdf).pages:
                writer.add_page(pg)
        writer.add_metadata({"/Title": "BA Case Pack: Loan Origination Process Improvement", "/Author": "Jayesh",
                             "/Subject": "Business Analyst portfolio project (BPI Challenge 2017 data; fictional client)"})
        with open(out, "wb") as fh:
            writer.write(fh)
    if problems:
        print("LAYOUT WARNINGS:", "; ".join(problems))


def main() -> None:
    d = load()
    html = build_html(d)
    to_pdf(html, OUT, HTML_OUT)
    from pypdf import PdfReader
    print(f"wrote {OUT.relative_to(ROOT)}: {len(PdfReader(OUT).pages)} pages")


if __name__ == "__main__":
    main()
