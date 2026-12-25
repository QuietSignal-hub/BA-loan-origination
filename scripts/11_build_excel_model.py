"""
11_build_excel_model.py: Build excel/benefits_model.xlsx, a live ROI model for Option B.

The workbook recalculates in Excel: change the scenario selector or any blue input and every benefit, cost,
cash-flow and summary cell updates. It mirrors scripts/05_benefits_model.py; a check cell compares the live NPV with
the script's result for the selected scenario. Sensitivity and option comparison sheets are snapshots from the script.

Colour code: blue = input, black = formula, green = link to another sheet.
Cost and benefit inputs are SIMULATED for portfolio purposes; volumes, baselines and targets are real (BPI 2017 log).
Run after 05_benefits_model.py.
"""

from __future__ import annotations

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from lo_common import PROCESSED, ROOT

BEN = PROCESSED / "benefits"
OUT = ROOT / "excel" / "benefits_model.xlsx"
F = "Arial"
BLUE, GREEN, BLACK, WHITE = "0000FF", "008000", "000000", "FFFFFF"
NAVY, LIGHT, YELLOW = "1F3A5F", "EEF3F8", "FFFF00"
EUR = '€#,##0;(€#,##0);"-"'
PCT = '0.0%;(0.0%);"-"'
NUM = '#,##0;(#,##0);"-"'
NUM2 = '#,##0.00;(#,##0.00);"-"'
thin = Side(style="thin", color="C8D0D8")
BOX = Border(top=thin, bottom=thin, left=thin, right=thin)


def font(color=BLACK, bold=False, size=10, italic=False):
    return Font(name=F, color=color, bold=bold, size=size, italic=italic)


def header(ws, row, values, widths=None):
    for j, v in enumerate(values, 1):
        c = ws.cell(row=row, column=j, value=v)
        c.font = font(WHITE, True)
        c.fill = PatternFill("solid", fgColor=NAVY)
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = BOX
    if widths:
        for j, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(j)].width = w


def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = font(NAVY, True, 14)
    ws["A2"] = sub
    ws["A2"].font = font("5B6770", italic=True, size=9)


# (key, label, unit, kind) kind: pct = stored as fraction, eur, num, int
INPUTS = [
    ("cases_offer_sent", "Applications with an offer sent per year", "cases", "int"),
    ("kpi03_baseline_pct", "KPI-03 offer return rate, baseline", "%", "pct"),
    ("kpi03_target_pct", "KPI-03 offer return rate, target", "%", "pct"),
    ("late_return_accept_ratio", "Accepted / returned for late-returned offers", "ratio", "num2"),
    ("payout_pct", "Accepted loans that pay out", "%", "pct"),
    ("avg_offered_amount_accepted_eur", "Average offered amount, accepted offers", "€", "eur"),
    ("contribution_pct", "Net lifetime contribution per paid-out loan", "% of amount", "pct"),
    ("kpi05_baseline_pct", "KPI-05 first-time-complete, baseline", "%", "pct"),
    ("kpi05_target_pct", "KPI-05 first-time-complete, target", "%", "pct"),
    ("excess_loop_staff_hours", "Extra staff hours caused by incomplete loops per year", "hours", "num"),
    ("staff_cost_eur_h", "Fully loaded staff cost", "€ / hour", "eur"),
    ("cancelled_waiting_docs", "Applications cancelled while waiting for documents per year", "cases", "int"),
    ("returned_accept_ratio", "Accepted share of returned applications", "ratio", "num2"),
    ("one_time_cost_eur", "Option B one-time cost (build, contingency, training)", "€", "eur"),
    ("annual_run_cost_eur", "Option B annual run cost", "€ / year", "eur"),
    ("discount_rate_pct", "Discount rate", "% / year", "pct"),
    ("ramp_months", "Adoption ramp after each release", "months", "int"),
    ("r1_share_return_pct", "Share of offer-return uplift from Release 1", "%", "pct"),
    ("r1_share_loop_pct", "Share of loop reduction from Release 1", "%", "pct"),
]


def build() -> None:
    inp = pd.read_csv(BEN / "inputs.csv").set_index("input")
    summ = pd.read_csv(BEN / "summary.csv").set_index("scenario")
    tornado = pd.read_csv(BEN / "tornado.csv")
    grid = pd.read_csv(BEN / "grid_npv.csv")
    be = pd.read_csv(BEN / "breakeven.csv").set_index("metric")["value"]
    hz = pd.read_csv(BEN / "horizon.csv")
    kt = pd.read_csv(BEN / "kpi_targets.csv")
    starts = summ.loc["Base", ["benefit_start_month_r1", "benefit_start_month_r2", "benefit_start_month_r3"]].astype(int).tolist()

    wb = Workbook()
    # ------------------------------------------------------------------ Cover
    ws = wb.active
    ws.title = "Cover"
    title(ws, "Benefits and ROI model: Loan origination improvement (Option B)",
          "Meridian Consumer Finance (fictional). Process data: BPI Challenge 2017 event log, 4TU.ResearchData.")
    rows = [
        ("Purpose", "Quantify the benefits, costs, ROI and payback of the recommended to-be process (doc 07, doc 12)."),
        ("IMPORTANT", "Cost and benefit inputs (margin, payout, staff cost, IT cost, ramp, release shares) are SIMULATED for "
                      "portfolio purposes. Volumes, baselines and KPI targets are REAL, from the 2016 event log."),
        ("How to use", "Pick a scenario on the Inputs sheet (cell C4) or overwrite any blue input. Every other sheet recalculates."),
        ("Sheets", "Inputs > Benefits > Cashflow > Summary are live. Scenarios, Sensitivity and Options are snapshots from "
                   "scripts/05_benefits_model.py (re-run the script to refresh)."),
        ("Colour code", "Blue text = input. Black = formula. Green = link to another sheet. Yellow fill = key lever."),
        ("Benefit levers", "L1 recovered offer returns (TB-01, TB-03); L2 staff hours saved from fewer incomplete loops "
                           "(TB-02, TB-06); L3 applications no longer cancelled while waiting for documents (TB-02, TB-06)."),
        ("Not monetised", "Shorter cycle time and customer experience; staff time redeployed from untargeted to targeted calls."),
        ("Source code", "scripts/05_benefits_model.py (Python model) and scripts/11_build_excel_model.py (this workbook)."),
    ]
    for i, (k, v) in enumerate(rows, 4):
        ws.cell(row=i, column=1, value=k).font = font(NAVY, True)
        c = ws.cell(row=i, column=2, value=v)
        c.font = font("C00000" if k == "IMPORTANT" else BLACK, k == "IMPORTANT")
        c.alignment = Alignment(wrap_text=True, vertical="top")
        ws.row_dimensions[i].height = 42
    ws.column_dimensions["A"].width = 18
    ws.column_dimensions["B"].width = 110

    # ------------------------------------------------------------------ Inputs
    wi = wb.create_sheet("Inputs")
    title(wi, "Inputs", "Blue = input. Column G is used by all formulas. Change the scenario in C4.")
    wi["A4"] = "Scenario"
    wi["A4"].font = font(NAVY, True)
    wi["C4"] = "Base"
    wi["C4"].font = font(BLUE, True)
    wi["C4"].fill = PatternFill("solid", fgColor=YELLOW)
    dv = DataValidation(type="list", formula1='"Pessimistic,Base,Optimistic"', allow_blank=False)
    wi.add_data_validation(dv)
    dv.add("C4")
    wi["D4"] = "=MATCH(C4,{\"Pessimistic\",\"Base\",\"Optimistic\"},0)"
    wi["D4"].font = font()
    wi["E4"] = "← scenario index"
    wi["E4"].font = font("5B6770", italic=True, size=9)
    header(wi, 6, ["Key", "Input", "Unit", "Pessimistic", "Base", "Optimistic", "Selected", "Source"],
           [26, 52, 12, 14, 14, 14, 14, 70])
    ref = {}
    for i, (key, label, unit, kind) in enumerate(INPUTS, 7):
        r = inp.loc[key]
        wi.cell(row=i, column=1, value=key).font = font("5B6770", size=9)
        wi.cell(row=i, column=2, value=label).font = font()
        wi.cell(row=i, column=3, value=unit).font = font()
        fmt = {"pct": PCT, "eur": EUR, "num": NUM, "int": NUM, "num2": NUM2}[kind]
        for j, sc in enumerate(["Pessimistic", "Base", "Optimistic"], 4):
            v = float(r[sc]) / 100 if kind == "pct" else float(r[sc])
            c = wi.cell(row=i, column=j, value=v)
            c.font = font(BLUE)
            c.number_format = fmt
        g = wi.cell(row=i, column=7, value=f"=INDEX(D{i}:F{i},$D$4)")
        g.font = font(bold=True)
        g.number_format = fmt
        src = r["source"]
        wi.cell(row=i, column=8, value=("REAL: " + src) if "SIMULATED" not in src and "target" not in src.lower()
                else src).font = font("5B6770", size=9)
        if key in ("kpi03_target_pct", "contribution_pct", "kpi05_target_pct"):
            for j in range(4, 8):
                wi.cell(row=i, column=j).fill = PatternFill("solid", fgColor=YELLOW)
        ref[key] = f"Inputs!$G${i}"
    n = 7 + len(INPUTS)
    wi.cell(row=n + 1, column=2, value="Timing (from the sprint plan, doc 09)").font = font(NAVY, True)
    for k, (lab, v) in enumerate([("Benefit start month, Release 1", starts[0]), ("Benefit start month, Release 2", starts[1]),
                                  ("Benefit start month, Release 3", starts[2]), ("Build months (one-time cost spread)", 5)]):
        rr = n + 2 + k
        wi.cell(row=rr, column=2, value=lab).font = font()
        c = wi.cell(row=rr, column=7, value=v)
        c.font = font(BLUE)
        ref[["s1", "s2", "s3", "build"][k]] = f"Inputs!$G${rr}"
    wi.cell(row=n + 7, column=2, value="Targets: pessimistic = best full month 2016; optimistic = best segment "
            "(staff-created for KPI-03, limit raise for KPI-05); base = midpoint.").font = font("5B6770", italic=True, size=9)
    wi.freeze_panes = "A7"

    # ------------------------------------------------------------------ Benefits (annual, steady state)
    wbn = wb.create_sheet("Benefits")
    title(wbn, "Annual benefits at full adoption", "All cells are formulas on the Inputs sheet (selected scenario).")
    header(wbn, 4, ["Lever / step", "Value", "Unit", "Formula logic"], [56, 16, 14, 70])
    R = ref
    lines = [
        ("L1 Offer-return uplift (percentage points)", f"={R['kpi03_target_pct']}-{R['kpi03_baseline_pct']}", PCT, "pts", "Target − baseline"),
        ("L1 Additional offers returned per year", f"=B5*{R['cases_offer_sent']}", NUM, "cases", "Uplift × applications with an offer sent"),
        ("L1 Additional accepted loans per year", f"=B6*{R['late_return_accept_ratio']}", NUM, "loans", "× accept ratio of late returns"),
        ("L1 Additional paid-out loans per year", f"=B7*{R['payout_pct']}", NUM, "loans", "× payout rate"),
        ("L1 Revenue benefit per year", f"=B8*{R['avg_offered_amount_accepted_eur']}*{R['contribution_pct']}", EUR, "€", "× average amount × contribution %"),
        ("Share of incomplete-loop cases avoided", f"=({R['kpi05_target_pct']}-{R['kpi05_baseline_pct']})/(1-{R['kpi05_baseline_pct']})", PCT, "%", "FTC gain ÷ baseline looped share"),
        ("L2 Staff hours saved per year", f"=B10*{R['excess_loop_staff_hours']}", NUM, "hours", "× extra staff hours caused by loops"),
        ("L2 Capacity benefit per year", f"=B11*{R['staff_cost_eur_h']}", EUR, "€", "× staff cost per hour"),
        ("L3 Document-stage cancellations recovered per year", f"=B10*{R['cancelled_waiting_docs']}", NUM, "cases", "Loops avoided share × cancelled waiting for documents"),
        ("L3 Additional accepted loans per year", f"=B13*{R['returned_accept_ratio']}", NUM, "loans", "× accepted share of returned applications"),
        ("L3 Revenue benefit per year", f"=B14*{R['payout_pct']}*{R['avg_offered_amount_accepted_eur']}*{R['contribution_pct']}", EUR, "€", "× payout × amount × contribution %"),
        ("Total benefit per year (L1 + L2 + L3)", "=B9+B12+B15", EUR, "€", "Sum of levers"),
    ]
    for i, (lab, f, fmt, unit, logic) in enumerate(lines, 5):
        wbn.cell(row=i, column=1, value=lab).font = font(bold=lab.startswith("Total"))
        c = wbn.cell(row=i, column=2, value=f)
        c.font = font(bold=lab.startswith("Total"))
        c.number_format = fmt
        wbn.cell(row=i, column=3, value=unit).font = font()
        wbn.cell(row=i, column=4, value=logic).font = font("5B6770", size=9)

    # ------------------------------------------------------------------ Cashflow (36 months)
    wc = wb.create_sheet("Cashflow")
    title(wc, "Monthly cash flow, 36 months (selected scenario)",
          "Benefits ramp in after each release; one-time cost spread over the build; run cost from Release 2.")
    header(wc, 4, ["Month", "R1 ramp", "R2 ramp", "R3 ramp", "L1 revenue", "L3 revenue", "L2 capacity", "Total benefit",
                   "One-time cost", "Run cost", "Net", "Cumulative", "Discount factor", "PV of net", "Payback flag"],
           [8, 9, 9, 9, 13, 13, 13, 13, 13, 12, 13, 14, 10, 13, 9])
    first, last = 5, 5 + 35
    for k in range(36):
        r = first + k
        wc.cell(row=r, column=1, value=k + 1).font = font()
        for col, s in [(2, R["s1"]), (3, R["s2"]), (4, R["s3"])]:
            c = wc.cell(row=r, column=col, value=f"=IF($A{r}<{s},0,MIN(1,($A{r}-{s}+1)/{R['ramp_months']}))")
            c.number_format = PCT
        f_ = {
            5: f"=Benefits!$B$9/12*({R['r1_share_return_pct']}*B{r}+(1-{R['r1_share_return_pct']})*C{r})",
            6: f"=Benefits!$B$15/12*({R['r1_share_loop_pct']}*B{r}+(1-{R['r1_share_loop_pct']})*D{r})",
            7: f"=Benefits!$B$12/12*({R['r1_share_loop_pct']}*B{r}+(1-{R['r1_share_loop_pct']})*D{r})",
            8: f"=E{r}+F{r}+G{r}",
            9: f"=IF($A{r}<={R['build']},{R['one_time_cost_eur']}/{R['build']},0)",
            10: f"=IF($A{r}>={R['s2']},{R['annual_run_cost_eur']}/12,0)",
            11: f"=H{r}-I{r}-J{r}",
            12: f"=K{r}" if k == 0 else f"=L{r - 1}+K{r}",
            13: f"=1/(1+{R['discount_rate_pct']})^($A{r}/12)",
            14: f"=K{r}*M{r}",
            15: f"=IF(L{r}>=0,A{r},\"\")",
        }
        for col, formula in f_.items():
            c = wc.cell(row=r, column=col, value=formula)
            c.font = font(GREEN if col in (5, 6, 7) else BLACK)
            c.number_format = NUM2 if col == 13 else (NUM if col == 15 else EUR)
    tr = last + 1
    wc.cell(row=tr, column=1, value="Total").font = font(bold=True)
    for col in (5, 6, 7, 8, 9, 10, 11, 14):
        c = wc.cell(row=tr, column=col, value=f"=SUM({get_column_letter(col)}{first}:{get_column_letter(col)}{last})")
        c.font = font(bold=True)
        c.number_format = EUR
    wc.freeze_panes = "B5"
    ch = LineChart()
    ch.title = "Cumulative net cash flow (€)"
    ch.y_axis.title = "€"
    ch.x_axis.title = "Month"
    ch.add_data(Reference(wc, min_col=12, min_row=4, max_row=last), titles_from_data=True)
    ch.set_categories(Reference(wc, min_col=1, min_row=first, max_row=last))
    ch.height, ch.width = 8, 18
    ch.roundedCorners = False
    ch.legend = None
    ch.x_axis.delete = False
    ch.y_axis.delete = False
    ch.title.overlay = False
    wc.add_chart(ch, "Q4")

    # ------------------------------------------------------------------ Summary
    wsu = wb.create_sheet("Summary")
    title(wsu, "Summary: Option B, 3 years (selected scenario)", "Live. Change the scenario on the Inputs sheet.")
    header(wsu, 4, ["Metric", "Value", "Note"], [46, 18, 70])
    srows = [
        ("Scenario", "=Inputs!C4", None, "Selected on Inputs"),
        ("Total benefit per year at full adoption", "=Benefits!B16", EUR, "L1 + L2 + L3"),
        ("Benefits over 3 years", f"=Cashflow!H{tr}", EUR, "With ramp-up after each release"),
        ("Costs over 3 years", f"=Cashflow!I{tr}+Cashflow!J{tr}", EUR, "One-time + run"),
        ("Net over 3 years", "=B7-B8", EUR, ""),
        ("NPV over 3 years", f"=Cashflow!N{tr}", EUR, "Monthly discounting"),
        ("ROI over 3 years", "=IF(B8=0,0,B9/B8)", PCT, "Net ÷ costs"),
        ("ROI over 3 years, revenue only", f"=IF(B8=0,0,(Cashflow!E{tr}+Cashflow!F{tr}-B8)/B8)", PCT, "Excludes staff capacity benefit"),
        ("Payback month", f"=IF(COUNT(Cashflow!O{first}:O{last})=0,\"Not within 36 months\",MIN(Cashflow!O{first}:O{last}))", NUM,
         "First month with cumulative net ≥ 0"),
        ("Additional accepted loans per year", "=Benefits!B7+Benefits!B14", NUM, "L1 + L3"),
        ("Staff hours saved per year", "=Benefits!B11", NUM, "L2"),
    ]
    for i, (lab, f, fmt, note) in enumerate(srows, 5):
        wsu.cell(row=i, column=1, value=lab).font = font(bold=lab.startswith(("NPV", "ROI over 3 years", "Payback")))
        c = wsu.cell(row=i, column=2, value=f)
        c.font = font(GREEN if "!" in f else BLACK, True)
        if fmt:
            c.number_format = fmt
        wsu.cell(row=i, column=3, value=note).font = font("5B6770", size=9)
    cr = 5 + len(srows) + 1
    wsu.cell(row=cr, column=1, value="Check vs Python model (NPV, selected scenario)").font = font(NAVY, True)
    wsu.cell(row=cr, column=2, value=f"=INDEX(Scenarios!B12:D12,Inputs!D4)").number_format = EUR
    wsu.cell(row=cr, column=3, value=f"=IF(ABS(B10-B{cr})<1,\"OK: matches scripts/05_benefits_model.py\",\"Inputs changed: differs from script snapshot\")").font = font(GREEN)
    k0 = cr + 2
    wsu.cell(row=k0, column=1, value="KPI targets (base scenario, from the Python model)").font = font(NAVY, True)
    header_row = k0 + 1
    for j, v in enumerate(["KPI", "Baseline 2016", "Target", "Basis"], 1):
        c = wsu.cell(row=header_row, column=j, value=v)
        c.font = font(WHITE, True)
        c.fill = PatternFill("solid", fgColor=NAVY)
    wsu.column_dimensions["D"].width = 50
    for i, r in enumerate(kt.itertuples(), header_row + 1):
        wsu.cell(row=i, column=1, value=r.kpi).font = font()
        for j, v in [(2, r.baseline), (3, r.target_base)]:
            c = wsu.cell(row=i, column=j, value=v)
            c.font = font(BLUE)
            c.number_format = NUM2
        wsu.cell(row=i, column=4, value=r.basis).font = font("5B6770", size=9)

    # ------------------------------------------------------------------ Scenarios (snapshot)
    wsc = wb.create_sheet("Scenarios")
    title(wsc, "Scenario results (snapshot from scripts/05_benefits_model.py)",
          "Pessimistic = low targets, pessimistic simulated inputs, high costs. Optimistic = the reverse.")
    header(wsc, 4, ["Metric", "Pessimistic", "Base", "Optimistic", "Option A only (base)"], [46, 16, 16, 16, 20])
    metrics = [("additional_accepted_loans_per_year", NUM), ("revenue_benefit_per_year_eur", EUR),
               ("staff_hours_saved_per_year", NUM), ("capacity_benefit_per_year_eur", EUR),
               ("total_benefit_per_year_eur", EUR), ("benefits_3yr_eur", EUR), ("costs_3yr_eur", EUR),
               ("npv_3yr_eur", EUR), ("roi_3yr_pct", PCT), ("payback_month", NUM)]
    for i, (m, fmt) in enumerate(metrics, 5):
        wsc.cell(row=i, column=1, value=m.replace("_", " ")).font = font()
        for j, sc in enumerate(["Pessimistic", "Base", "Optimistic", "Option A only (base)"], 2):
            v = summ.loc[sc, m]
            v = None if pd.isna(v) else (float(v) / 100 if m.endswith("_pct") else float(v))
            c = wsc.cell(row=i, column=j, value=v if v is not None else "Not within 36 months")
            c.font = font(BLUE)
            c.number_format = fmt
    # NPV must sit on row 12 for the Summary check
    assert metrics[7][0] == "npv_3yr_eur"

    # ------------------------------------------------------------------ Sensitivity (snapshot)
    wse = wb.create_sheet("Sensitivity")
    title(wse, "Sensitivity of 3-year NPV, base scenario (snapshot)", "One input at a time between its pessimistic and optimistic value.")
    header(wse, 4, ["Input", "Pessimistic value", "Base value", "Optimistic value", "NPV pessimistic", "NPV optimistic", "Swing"],
           [26, 16, 14, 16, 16, 16, 14])
    for i, r in enumerate(tornado.itertuples(), 5):
        vals = [r.input, r.pessimistic_value, r.base_value, r.optimistic_value, r.npv_pessimistic, r.npv_optimistic, r.swing]
        for j, v in enumerate(vals, 1):
            c = wse.cell(row=i, column=j, value=v)
            c.font = font(BLUE if j > 1 else BLACK)
            c.number_format = EUR if j >= 5 else NUM2
    tend = 4 + len(tornado)
    bc = BarChart()
    bc.type = "bar"
    bc.title = "NPV swing by input (€)"
    bc.add_data(Reference(wse, min_col=7, min_row=4, max_row=tend), titles_from_data=True)
    bc.set_categories(Reference(wse, min_col=1, min_row=5, max_row=tend))
    bc.height, bc.width = 8, 16
    bc.roundedCorners = False
    bc.legend = None
    bc.x_axis.delete = False
    bc.y_axis.delete = False
    bc.title.overlay = False
    wse.add_chart(bc, "I4")
    g0 = tend + 3
    wse.cell(row=g0, column=1, value="Two-way: 3-year NPV by offer-return uplift (rows, percentage points) and contribution margin (columns)").font = font(NAVY, True)
    for j, col in enumerate(grid.columns, 1):
        c = wse.cell(row=g0 + 1, column=j, value=col.replace("margin_", "").replace("kpi03_uplift_pts", "Uplift (pts)"))
        c.font = font(WHITE, True)
        c.fill = PatternFill("solid", fgColor=NAVY)
    for i, row in enumerate(grid.itertuples(index=False), g0 + 2):
        for j, v in enumerate(row, 1):
            c = wse.cell(row=i, column=j, value=float(v))
            c.font = font(BLUE)
            c.number_format = NUM2 if j == 1 else EUR
            if j > 1 and v < 0:
                c.fill = PatternFill("solid", fgColor="FADBD8")
    b0 = g0 + 3 + len(grid)
    wse.cell(row=b0, column=1, value="Break-even").font = font(NAVY, True)
    for k, (m, v) in enumerate(be.items(), 1):
        wse.cell(row=b0 + k, column=1, value=m.replace("_", " ")).font = font()
        wse.cell(row=b0 + k, column=2, value=float(v)).font = font(BLUE)

    # ------------------------------------------------------------------ Options (snapshot)
    wo = wb.create_sheet("Options")
    title(wo, "Option A vs Option B over 3 and 5 years (snapshot)", "Option A = Release 1 only. Increment = the R2 + R3 build.")
    header(wo, 4, ["Case", "Years", "Benefits", "Costs", "NPV", "ROI", "Payback month"], [34, 8, 16, 16, 16, 10, 14])
    for i, r in enumerate(hz.itertuples(), 5):
        vals = [r.case, r.years, r.benefits_eur, r.costs_eur, r.npv_eur,
                None if pd.isna(r.roi_pct) else r.roi_pct / 100, None if pd.isna(r.payback_month) else r.payback_month]
        for j, v in enumerate(vals, 1):
            c = wo.cell(row=i, column=j, value=v)
            c.font = font(BLUE if j > 2 else BLACK)
            c.number_format = {3: EUR, 4: EUR, 5: EUR, 6: PCT}.get(j, "General")

    for s in wb.worksheets:
        s.sheet_view.showGridLines = False
    wb.calculation.fullCalcOnLoad = True
    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)
    print(f"wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    build()
