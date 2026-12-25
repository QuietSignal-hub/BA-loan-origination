"""
07_build_diagrams.py: Generate draw.io (diagrams.net) source files for the BA diagrams.

Numbers printed on diagrams are read from data/processed/profile/ so they always match the scripts.
Open the .drawio files in draw.io / diagrams.net to polish and export PNG/PDF.

Phase 1: diagrams/01_sipoc.drawio
Phase 2: diagrams/02_as_is_bpmn.drawio (+ a PNG preview rendered with matplotlib for the docs)
Phase 3: diagrams/05_to_be_bpmn.drawio (+ PNG preview), changes highlighted in green
"""

from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROFILE = ROOT / "data" / "processed" / "profile"
MINING = ROOT / "data" / "processed" / "mining"
KPI = ROOT / "data" / "processed" / "kpi"
EVIDENCE = ROOT / "data" / "processed" / "evidence"
OUT = ROOT / "diagrams"

NAVY, TEAL, GREY, LIGHT = "#1F3A5F", "#2A7F8E", "#5B6770", "#EEF3F8"
RED, AMBER = "#C0392B", "#FDF2E9"


class Drawio:
    def __init__(self, name: str, width: int, height: int):
        self.name, self.w, self.h = name, width, height
        self.cells: list[str] = []
        self.items: dict[str, dict] = {}
        self.edges: list[dict] = []
        self._id = 2

    def _next(self) -> str:
        self._id += 1
        return f"c{self._id}"

    def box(self, x, y, w, h, text, fill="#FFFFFF", stroke=GREY, font=GREY, size=11, bold=False,
            align="center", rounded=True, html=True) -> str:
        cid = self._next()
        style = (f"rounded={int(rounded)};whiteSpace=wrap;html={int(html)};fillColor={fill};strokeColor={stroke};"
                 f"fontColor={font};fontSize={size};fontStyle={1 if bold else 0};align={align};"
                 f"verticalAlign={'middle' if align == 'center' else 'top'};spacingLeft=8;spacingTop=6;arcSize=6;")
        self._vertex(cid, text, style, x, y, w, h)
        self.items[cid] = dict(kind="rect", x=x, y=y, w=w, h=h, text=text, fill=fill, stroke=stroke, font=font,
                               size=size, bold=bold, align=align, sw=1)
        return cid

    def _vertex(self, cid, text, style, x, y, w, h):
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(text, {chr(34): "&quot;"})}" style="{style}" vertex="1" parent="1">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')

    def shape(self, kind, x, y, w, h, text="", fill="#FFFFFF", stroke=NAVY, font=NAVY, size=10, sw=1.5,
              bold=False) -> str:
        """kind: task | start | end | gateway | lane | marker"""
        cid = self._next()
        base = {"task": "rounded=1;arcSize=12;", "start": "ellipse;", "end": "ellipse;", "gateway": "rhombus;",
                "lane": "rounded=0;", "marker": "ellipse;"}[kind]
        style = (f"{base}whiteSpace=wrap;html=1;fillColor={fill};strokeColor={stroke};fontColor={font};"
                 f"fontSize={size};strokeWidth={sw};fontStyle={1 if bold else 0};")
        if kind == "lane":
            style += "verticalAlign=middle;align=left;spacingLeft=8;"
        self._vertex(cid, text, style, x, y, w, h)
        self.items[cid] = dict(kind=kind, x=x, y=y, w=w, h=h, text=text, fill=fill, stroke=stroke, font=font,
                               size=size, bold=bold, align="left" if kind == "lane" else "center", sw=sw)
        return cid

    def arrow(self, src: str, dst: str, color=TEAL, label: str = "", dashed: bool = False) -> None:
        cid = self._next()
        self.cells.append(
            f'<mxCell id="{cid}" value="{escape(label)}" style="endArrow=block;endFill=1;strokeColor={color};'
            f'strokeWidth=1.5;dashed={int(dashed)};edgeStyle=orthogonalEdgeStyle;html=1;fontSize=9;" edge="1" '
            f'parent="1" source="{src}" target="{dst}"><mxGeometry relative="1" as="geometry"/></mxCell>')
        self.edges.append(dict(src=src, dst=dst, color=color, label=label, dashed=dashed))

    def render_png(self, path: Path) -> None:
        """Approximate preview of the diagram (draw.io remains the editable master)."""
        import re

        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

        def plain(t):
            t = re.sub(r"<br\s*/?>", "\n", t)
            t = re.sub(r"<[^>]+>", "", t)
            return t.replace("&nbsp;", " ").replace("&#8226;", "•").replace("&amp;", "&")

        fig = plt.figure(figsize=(self.w / 100, self.h / 100), dpi=150)
        ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, self.w); ax.set_ylim(self.h, 0); ax.axis("off")
        for it in self.items.values():
            x, y, w, h, k = it["x"], it["y"], it["w"], it["h"], it["kind"]
            kw = dict(facecolor=it["fill"], edgecolor=it["stroke"], linewidth=it["sw"])
            if k in ("start", "end", "marker"):
                ax.add_patch(Ellipse((x + w / 2, y + h / 2), w, h, **kw))
            elif k == "gateway":
                ax.add_patch(Polygon([(x + w / 2, y), (x + w, y + h / 2), (x + w / 2, y + h), (x, y + h / 2)], **kw))
            elif k in ("lane",) or it.get("align") == "left" and k == "rect":
                ax.add_patch(Rectangle((x, y), w, h, **kw))
            else:
                ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=8", **kw))
            fs = it["size"] * 0.72
            txt = plain(it["text"])
            if k == "lane":
                ax.text(x + 14, y + h / 2, txt, rotation=90, ha="center", va="center", fontsize=fs + 1,
                        color=it["font"], fontweight="bold")
            elif k in ("start", "end") and txt:
                ax.text(x + w / 2, y + h + 4, txt, ha="center", va="top", fontsize=fs, color=it["font"])
            elif it["align"] == "left":
                import textwrap
                per = max(10, int((w - 16) / (it["size"] * 0.56)))
                txt = "\n".join(textwrap.fill(par, per) for par in txt.split("\n"))
                ax.text(x + 8, y + 6, txt, ha="left", va="top", fontsize=fs, color=it["font"],
                        fontweight="bold" if it["bold"] else "normal", linespacing=1.35)
            else:
                import textwrap
                per = max(8, int((w - 12) / (it["size"] * 0.58)))
                txt = "\n".join(textwrap.fill(par, per) for par in txt.split("\n"))
                ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, color=it["font"],
                        fontweight="bold" if it["bold"] else "normal", linespacing=1.25)
        for e in self.edges:
            a, b = self.items[e["src"]], self.items[e["dst"]]
            ax_, ay = a["x"] + a["w"] / 2, a["y"] + a["h"] / 2
            bx, by = b["x"] + b["w"] / 2, b["y"] + b["h"] / 2
            if abs(bx - ax_) >= abs(by - ay):
                sx = a["x"] + (a["w"] if bx > ax_ else 0); tx = b["x"] + (0 if bx > ax_ else b["w"])
                if abs(by - ay) < 2:
                    pts = [(sx, ay), (tx, by)]
                else:
                    mx = (sx + tx) / 2; pts = [(sx, ay), (mx, ay), (mx, by), (tx, by)]
            else:
                sy = a["y"] + (a["h"] if by > ay else 0); ty = b["y"] + (0 if by > ay else b["h"])
                if abs(bx - ax_) < 2:
                    pts = [(ax_, sy), (bx, ty)]
                else:
                    pts = [(ax_, sy), (ax_, (sy + ty) / 2), (bx, (sy + ty) / 2), (bx, ty)]
            xs, ys = zip(*pts)
            ax.plot(xs[:-1] + (xs[-1],), ys, color=e["color"], lw=1.3, ls="--" if e["dashed"] else "-",
                    solid_capstyle="butt")
            ax.annotate("", xy=pts[-1], xytext=pts[-2],
                        arrowprops=dict(arrowstyle="-|>", color=e["color"], lw=1.3, shrinkA=0, shrinkB=0))
            if e["label"]:
                k = max(0, len(pts) // 2 - 1)
                lx, ly = (pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2
                ax.text(lx + 4, ly - 4, e["label"], fontsize=7, color=GREY, ha="left", va="bottom",
                        bbox=dict(facecolor="white", edgecolor="none", pad=0.5))
        fig.savefig(path, facecolor="white")
        plt.close(fig)
        print(f"wrote {path.relative_to(ROOT)}")

    def save(self, path: Path) -> None:
        xml = (f'<mxfile host="python" type="device"><diagram name="{escape(self.name)}" id="{path.stem}">'
               f'<mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
               f'arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" pageHeight="{self.h}" '
               f'math="0" shadow="0"><root><mxCell id="0"/><mxCell id="1" parent="0"/>'
               + "".join(self.cells) + "</root></mxGraphModel></diagram></mxfile>")
        path.write_text(xml, encoding="utf-8")
        print(f"wrote {path.relative_to(ROOT)}")


def bullets(items: list[str]) -> str:
    return "<br>".join(f"&#8226; {escape(i)}" for i in items)


def sipoc() -> None:
    act = pd.read_csv(PROFILE / "activity_counts.csv").set_index("concept:name")["cases"]
    head = pd.read_csv(PROFILE / "discovery_headlines.csv").set_index("metric")["value"]
    summ = pd.read_csv(PROFILE / "dataset_summary.csv").set_index("metric")["value"]
    n = int(head["cases_total"])

    def k(a: str) -> str:
        return f"{int(act[a]):,}"

    d = Drawio("SIPOC: Loan origination", 1400, 900)
    d.box(20, 20, 1360, 50, "SIPOC: Online consumer loan origination (Meridian Consumer Finance)",
          fill=NAVY, stroke=NAVY, font="#FFFFFF", size=18, bold=True, rounded=False)
    d.box(20, 72, 1360, 26, f"Case counts from the BPI Challenge 2017 event log, {n:,} applications filed in 2016. "
          "Client name is fictional; data is real. Source: data/processed/profile/",
          fill="#FFFFFF", stroke="#FFFFFF", size=10)

    cols = [("S", "Suppliers"), ("I", "Inputs"), ("P", "Process"), ("O", "Outputs"), ("C", "Customers")]
    widths = [220, 260, 360, 260, 220]
    xs, x = [], 20
    for w in widths:
        xs.append(x)
        x += w + 10
    for (letter, title), cx, w in zip(cols, xs, widths):
        d.box(cx, 110, w, 44, f"<b>{letter}</b> &nbsp;{title}", fill=TEAL, stroke=TEAL, font="#FFFFFF", size=14)

    suppliers = ["Applicants (online form)", "Loan Officers (staff-created applications)",
                 "Credit bureau / scoring", "Applicant's employer and bank (documents)",
                 "Loan origination system and workflow engine", "Fraud team", "Compliance (policy, rules)"]
    inputs = ["Application data: amount, loan goal, application type",
              "Customer identity and contact details", "Credit score", "Income and ID documents",
              "Signed offer returned by customer", "Lending and pricing policy", "Fraud indicators"]
    outputs = [f"Accepted loan, awaiting payout (A_Pending): {k('A_Pending')}",
               f"Denied application (A_Denied): {k('A_Denied')}",
               f"Cancelled application (A_Cancelled): {k('A_Cancelled')}",
               f"Loan offers ({int(summ['offers']):,} created)","Credit decision record and audit trail",
               "Event log for reporting"]
    customers = ["Applicants", "Head of Consumer Lending", "Payout / loan servicing",
                 "Compliance and internal audit", "Finance", "Data and BI team"]
    for items, cx, w in [(suppliers, xs[0], widths[0]), (inputs, xs[1], widths[1]),
                         (outputs, xs[3], widths[3]), (customers, xs[4], widths[4])]:
        d.box(cx, 164, w, 600, bullets(items), fill=LIGHT, stroke=LIGHT, size=12, align="left", rounded=False)

    steps = [
        ("1. Apply / capture lead", f"A_Create Application, A_Submitted<br>W_Handle leads: {k('W_Handle leads')} cases"),
        ("2. Complete application", f"A_Concept, W_Complete application<br>A_Accepted: {k('A_Accepted')} cases"),
        ("3. Create and send offer(s)",
         f"O_Create Offer, O_Sent (mail and online): {k('O_Sent (mail and online)')} cases<br>"
         f"O_Sent (online only): {k('O_Sent (online only)')} cases; W_Call after offers"),
        ("4. Customer returns offer", f"O_Returned: {k('O_Returned')} cases"),
        ("5. Validate file and documents",
         f"A_Validating: {k('A_Validating')} cases<br>A_Incomplete loop: {k('A_Incomplete')} cases<br>"
         f"W_Assess potential fraud: {k('W_Assess potential fraud')} cases"),
        ("6. Decide", f"A_Pending {k('A_Pending')} · A_Denied {k('A_Denied')} · A_Cancelled {k('A_Cancelled')}"),
    ]
    ids, y = [], 164
    for title, detail in steps:
        ids.append(d.box(xs[2], y, widths[2], 86, f"<b>{escape(title)}</b><br><font style='font-size:10px'>{detail}</font>",
                         fill="#FFFFFF", stroke=NAVY, font=NAVY, size=13))
        y += 102
    for a, b in zip(ids, ids[1:]):
        d.arrow(a, b)

    d.box(20, 780, 1360, 60,
          "<b>Process boundary.</b> Starts: application created (online or by staff). Ends: application reaches "
          "A_Pending, A_Denied or A_Cancelled. Out of scope: marketing before the application, payout and servicing. "
          f"Online-submitted: {int(head['cases_submitted_online']):,}; staff-created: {int(head['cases_created_by_staff']):,}.",
          fill="#FFFFFF", stroke=GREY, size=11, align="left", rounded=False)
    OUT.mkdir(exist_ok=True)
    d.save(OUT / "01_sipoc.drawio")
    d.render_png(ROOT / "docs" / "img" / "sipoc.png")


def _metrics() -> dict:
    hs = pd.read_csv(EVIDENCE / "hypothesis_summary.csv").set_index("metric")["value"]
    m = {k: v for k, v in hs.items()}
    m.update(pd.read_csv(PROFILE / "discovery_headlines.csv").set_index("metric")["value"].to_dict())
    m.update({f"kpi::{k}": v for k, v in pd.read_csv(KPI / "kpi_baseline.csv").set_index("kpi")["baseline"].items()})
    m.update({f"ho::{k}": v for k, v in pd.read_csv(MINING / "handoff_summary.csv").set_index("metric")["value"].items()})
    dec = pd.read_csv(EVIDENCE / "cycle_time_decomposition.csv").set_index("segment")["pct_of_cycle_time"]
    m["dec_offer_wait"] = dec[[i for i in dec.index if i.startswith("B ")][0]]
    m["dec_docs_wait"] = dec[[i for i in dec.index if i.startswith("C ")][0]]
    m["dec_internal_val"] = dec[[i for i in dec.index if i.startswith("D ")][0]]
    f = pd.read_csv(MINING / "funnel.csv").set_index("stage")["lost_from_previous"]
    m["never_returned"] = f[[i for i in f.index if i.startswith("4 ")][0]]
    return m


def as_is_bpmn() -> None:
    m = _metrics()
    i = lambda k: f"{int(round(float(m[k]))):,}"  # noqa: E731
    f1 = lambda k: f"{float(m[k]):.1f}"  # noqa: E731

    W, H = 2000, 1050
    d = Drawio("As-is BPMN: Loan origination", W, H)
    d.box(20, 16, W - 40, 44, "As-is process: online consumer loan origination (Meridian Consumer Finance), 2016",
          fill=NAVY, stroke=NAVY, font="#FFFFFF", size=17, bold=True, rounded=False)
    d.box(20, 62, W - 40, 24, "BPMN 2.0 style swim lanes. Numbers from the BPI Challenge 2017 event log (scripts 02-04). "
          "Lanes are functional roles inferred from work items (assumption A-09). Red markers = bottlenecks (see panel).",
          fill="#FFFFFF", stroke="#FFFFFF", size=10, rounded=False)

    lanes = ["Customer", "System", "Loan Officer", "Validator", "Fraud team"]
    LY, LH, LX = 100, 150, 20
    ys = {}
    for k, name in enumerate(lanes):
        y = LY + k * LH
        ys[name] = y
        d.shape("lane", LX, y, 40, LH, name, fill=LIGHT, stroke=GREY, font=NAVY, size=12, sw=1, bold=True)
        d.shape("lane", LX + 40, y, W - 80, LH, "", fill="#FFFFFF", stroke="#C8D0D8", sw=1)

    def mid(lane, h):
        return ys[lane] + (LH - h) / 2

    T = dict(w=150, h=64)
    # --- Customer lane
    s0 = d.shape("start", 90, mid("Customer", 36), 36, 36, "Needs a loan", sw=1.5)
    c_apply = d.shape("task", 160, mid("Customer", 64), 150, 64,
                      f"Apply<br>online form: {i('cases_submitted_online')}<br>via staff: {i('cases_created_by_staff')}")
    c_offer = d.shape("task", 860, mid("Customer", 70), 170, 70,
                      f"Receive offer, decide,<br>sign and return<br>median {f1('median_days_offer_to_return')} days")
    c_docs = d.shape("task", 1330, mid("Customer", 64), 160, 64,
                     "Send missing<br>documents<br>median 1.0 day per loop")
    # --- System lane
    sy_reg = d.shape("task", 350, mid("System", 64), 150, 64, "Register application<br>A_Create Application<br>A_Submitted")
    sy_gw = d.shape("gateway", 1085, mid("System", 56), 56, 56, "")
    d.box(1040, ys["System"] + 8, 150, 30, "Returned within<br>30 days?", fill="#FFFFFF", stroke="#FFFFFF",
          font=NAVY, size=9)
    sy_cancel = d.shape("task", 1180, ys["System"] + 80, 150, 56,
                        f"Auto-cancel<br>A_Cancelled: {i('cancellations_in_30_day_window')}", fill=AMBER, stroke=RED)
    e_cancel = d.shape("end", 1370, ys["System"] + 90, 36, 36, "Cancelled", sw=3.5, stroke=RED)
    sy_pend = d.shape("task", 1760, mid("System", 56), 150, 56, f"A_Pending<br>accepted loan: {i('outcome_cases::Pending (accepted, awaiting payout)')}")
    e_pend = d.shape("end", 1930, mid("System", 36), 36, 36, "Loan", sw=3.5)
    # --- Loan Officer lane
    lo_comp = d.shape("task", 350, mid("Loan Officer", 70), 160, 70,
                      "Handle lead and<br>complete application<br>A_Concept, A_Accepted")
    lo_offer = d.shape("task", 560, mid("Loan Officer", 70), 160, 70,
                       f"Create and send<br>offer(s), mail + online<br>first offer: {float(m['kpi::KPI-07 Time to first offer median (days)']):.2f} d median")
    lo_call = d.shape("task", 860, mid("Loan Officer", 70), 170, 70,
                      f"Call after offer<br>one call, ~day {float(m['median_days_to_first_followup']):.0f}<br>none in {f1('pct_cases_with_no_followup_call')}% of cases")
    # --- Validator lane
    v_val = d.shape("task", 1180, mid("Validator", 64), 150, 64, f"Validate application<br>A_Validating<br>{i('cases_validated')} cases")
    v_gw = d.shape("gateway", 1390, mid("Validator", 56), 56, 56, "")
    d.box(1350, ys["Validator"] + 6, 140, 30, "File<br>complete?", fill="#FFFFFF", stroke="#FFFFFF", font=NAVY, size=9)
    v_inc = d.shape("task", 1330, ys["Validator"] - 0 + 98, 160, 46,
                    f"Call for missing docs<br>A_Incomplete: {i('cases_with_incomplete')} cases", fill=AMBER, stroke=RED)
    v_dec = d.shape("gateway", 1560, mid("Validator", 56), 56, 56, "")
    d.box(1520, ys["Validator"] + 6, 140, 30, "Approve?", fill="#FFFFFF", stroke="#FFFFFF", font=NAVY, size=9)
    v_deny = d.shape("task", 1660, ys["Validator"] + 86, 140, 50, f"A_Denied<br>{i('outcome_cases::Denied by institute')}")
    e_deny = d.shape("end", 1840, ys["Validator"] + 93, 36, 36, "Denied", sw=3.5)
    # --- Fraud lane
    fr = d.shape("task", 1180, mid("Fraud team", 60), 150, 60, "Assess potential fraud<br>303 cases")

    for a, b, lab, dash in [
        (s0, c_apply, "", False), (c_apply, sy_reg, "online", False), (sy_reg, lo_comp, "", False),
        (lo_comp, lo_offer, "", False), (lo_offer, c_offer, "offer sent", False), (lo_offer, lo_call, "", True),
        (c_offer, sy_gw, "", False), (sy_gw, sy_cancel, "no", False), (sy_cancel, e_cancel, "", False),
        (sy_gw, v_val, "yes", False), (v_val, v_gw, "", False), (v_gw, v_inc, "no", False),
        (v_inc, c_docs, "", False), (c_docs, v_val, "re-validate", False), (v_gw, v_dec, "yes", False),
        (v_dec, sy_pend, "yes", False), (sy_pend, e_pend, "", False), (v_dec, v_deny, "no", False),
        (v_deny, e_deny, "", False), (v_val, fr, "flag", True),
    ]:
        d.arrow(a, b, label=lab, dashed=dash)

    def marker(x, y, n):
        d.shape("marker", x, y, 26, 26, f"B{n}", fill=RED, stroke=RED, font="#FFFFFF", size=10, bold=True)

    marker(1026, ys["Customer"] + 30, 1)
    marker(1316, ys["System"] + 72, 2)
    marker(1476, ys["Validator"] + 90, 3)
    marker(1016, ys["Loan Officer"] + 20, 4)
    marker(146, ys["Customer"] + 30, 5)

    py = LY + 5 * LH + 20
    d.box(20, py, W - 40, 24, "Bottlenecks and evidence (real data)", fill=RED, stroke=RED, font="#FFFFFF",
          size=12, bold=True, rounded=False)
    notes = [
        (f"<b>B1 Offer wait.</b> Customers take a median {f1('median_days_offer_to_return')} days to return an offer; "
         f"this is {f1('dec_offer_wait')}% of an accepted loan's elapsed time. {i('never_returned')} applications "
         f"never return the offer. Mailed offers come back in {f1('median_days_to_return_mail')} days vs "
         f"{f1('median_days_to_return_online')} days for online-only, with the same first-offer acceptance "
         f"({f1('first_offer_pct_accepted_mail')}% vs {f1('first_offer_pct_accepted_online')}%)."),
        (f"<b>B2 Passive 30-day auto-cancel.</b> {i('cancellations_in_30_day_window')} cancellations "
         f"({f1('pct_cancellations_in_30_day_window')}% of all) happen 30 days after the last offer, "
         f"{f1('pct_of_30_day_cancellations_by_system')}% of them by the system account. An offer not back by day 14 "
         f"still returns {f1('pct_still_returned_if_not_by_day_14')}% of the time; by day 21, "
         f"{f1('pct_still_returned_if_not_by_day_21')}%."),
        (f"<b>B3 Incomplete-document loop.</b> {100 - float(m['pct_validated_first_time_complete']):.1f}% of validated "
         f"files need at least one loop. Median cycle time of accepted loans: {f1('accepted_median_cycle_0_loops')} days "
         f"with no loop, {f1('accepted_median_cycle_1_loop')} with one, {f1('accepted_median_cycle_3plus_loops')} with "
         f"three or more. Waiting for documents is {f1('dec_docs_wait')}% of accepted-loan time."),
        (f"<b>B4 One follow-up call, then silence.</b> Median first follow-up on day "
         f"{float(m['median_days_to_first_followup']):.1f}; {f1('pct_cases_with_exactly_one_followup')}% of cases get "
         f"exactly one call, {f1('pct_cases_with_no_followup_call')}% none. Offers still out at day 7: return rate "
         f"{f1('landmark7_returned_called')}% if called vs {f1('landmark7_returned_not_called')}% if not, so the "
         f"current call adds no measurable lift."),
        (f"<b>B5 Online applicants convert less.</b> New credit: {f1('pct_accepted_online_new_credit')}% accepted from "
         f"the online form vs {f1('pct_accepted_staff_new_credit')}% when staff create the application; cancellations "
         f"{f1('pct_cancelled_online_new_credit')}% vs {f1('pct_cancelled_staff_new_credit')}%. Handoffs: median "
         f"{float(m['ho::median_staff_per_case']):.0f} staff per case."),
    ]
    nw = (W - 40 - 4 * 10) / 5
    for k, t in enumerate(notes):
        d.box(20 + k * (nw + 10), py + 30, nw, 125, t, fill=AMBER, stroke="#E8C6A0", font="#333333", size=10,
              align="left", rounded=False)
    OUT.mkdir(exist_ok=True)
    d.save(OUT / "02_as_is_bpmn.drawio")
    d.render_png(ROOT / "docs" / "img" / "as_is_bpmn.png")


def _fishbone(name: str, title: str, problem: str, cats: list[tuple[str, list[str]]], fname: str) -> None:
    """Ishikawa diagram: six category boxes feeding a spine into the problem 'head'."""
    W, H = 1800, 790
    d = Drawio(name, W, H)
    d.box(20, 16, W - 40, 44, title, fill=NAVY, stroke=NAVY, font="#FFFFFF", size=17, bold=True, rounded=False)
    d.box(20, 62, W - 40, 24, "Causes tagged with root-cause IDs (RC-xx) and backed by event-log evidence "
          "(scripts 02-04). Source: BPI Challenge 2017; client name fictional.",
          fill="#FFFFFF", stroke="#FFFFFF", size=10, rounded=False)
    sy = 420
    head = d.shape("task", 1540, sy - 75, 240, 150, problem, fill=RED, stroke=RED, font="#FFFFFF", size=13, bold=True)
    tail = d.shape("marker", 40, sy - 3, 6, 6, "", fill=NAVY, stroke=NAVY, sw=1)
    xs = [330, 830, 1310]
    anchors = [d.shape("marker", x - 3, sy - 3, 6, 6, "", fill=NAVY, stroke=NAVY, sw=1) for x in xs]
    d.arrow(tail, anchors[0], color=NAVY)
    d.arrow(anchors[0], anchors[1], color=NAVY)
    d.arrow(anchors[1], anchors[2], color=NAVY)
    d.arrow(anchors[2], head, color=NAVY)
    for k, (cat, causes) in enumerate(cats):
        x = xs[k % 3]
        top = k < 3
        y = 110 if top else 580
        hdr = d.box(x - 215, y if top else y + 140, 430, 30, cat, fill=TEAL, stroke=TEAL, font="#FFFFFF",
                    size=12, bold=True, rounded=False)
        body = d.box(x - 215, y + 30 if top else y, 430, 140, bullets(causes), fill=LIGHT, stroke="#C8D0D8",
                     font="#222222", size=10, align="left", rounded=False)
        d.arrow(body if top else body, anchors[k % 3], color=NAVY)
    OUT.mkdir(exist_ok=True)
    d.save(OUT / f"{fname}.drawio")
    d.render_png(ROOT / "docs" / "img" / f"{fname}.png")


def fishbones() -> None:
    m = _metrics()
    f1 = lambda k: f"{float(m[k]):.1f}"  # noqa: E731
    i = lambda k: f"{int(round(float(m[k]))):,}"  # noqa: E731
    _fishbone(
        "Fishbone: lost applicants", "Root cause analysis (Ishikawa): why applicants are lost after the offer",
        f"P1: {i('never_returned')} offers never returned; {f1('kpi::KPI-02 Cancellation rate %')}% of closed "
        "applications cancelled",
        [
            ("Process", [f"RC-01 Offer goes by mail + online by default ({f1('pct_first_offers_mail_and_online')}% of first offers); signed paper return",
                         f"RC-03 One follow-up call ~day {float(m['median_days_to_first_followup']):.0f}, same for every customer",
                         "RC-07 Online applicants get no human contact before the offer"]),
            ("Policy and rules", [f"RC-02 Fixed 30-day auto-cancel: {i('cancellations_in_30_day_window')} cancellations",
                                  "No reminder or escalation step before cancellation",
                                  "No rule to extend or re-offer for engaged customers"]),
            ("Technology", [f"Mailed offers return {f1('mail_minus_online_median_days_to_return')} days slower than online-only",
                            "No e-signature on the offer",
                            "No automated reminders (e-mail / SMS) in the workflow engine"]),
            ("Customer", [f"Interest fades fast: offers out at day 14 return {f1('pct_still_returned_if_not_by_day_14')}% of the time, at day 21 {f1('pct_still_returned_if_not_by_day_21')}%",
                          "Customer may be comparing offers from other lenders (interview, simulated)",
                          "Unclear what to send back and by when (INT-05, simulated)"]),
            ("People", [f"Follow-up call shows no lift ({f1('landmark7_returned_called')}% vs {f1('landmark7_returned_not_called')}% returned)",
                        "Calls made in list order, not by drop-out risk (INT-02, simulated)",
                        f"Never-returned cases got {float(m['followup_calls_per_never_returned_case']):.2f} calls on average"]),
            ("Measurement", ["RC-08 No KPI or alert on offer age",
                             "Cancellation reason not captured",
                             "Contact attempts and outcomes not logged as data"]),
        ],
        "03_fishbone_lost_applicants")
    _fishbone(
        "Fishbone: incomplete files", "Root cause analysis (Ishikawa): why files come back incomplete",
        f"P2: {100 - float(m['pct_validated_first_time_complete']):.1f}% of validated files need at least one "
        "incomplete-document loop",
        [
            ("Process", ["RC-04 Document checklist not given or checked before the offer is signed",
                         "Validation only starts after the signed offer is back",
                         f"Each loop adds days: {f1('accepted_median_cycle_0_loops')} → {f1('accepted_median_cycle_1_loop')} → {f1('accepted_median_cycle_3plus_loops')} days (0, 1, 3+ loops)"]),
            ("Policy and rules", ["Document requirements not tailored to application type or amount",
                                  "No rule for accepting partial files or conditional approval",
                                  "Fraud and compliance checks must stay (INT-04, INT-07, simulated)"]),
            ("Technology", ["RC-05 Missing items chased by phone; no upload portal",
                            "System records that a file is incomplete, not what is missing",
                            "No document-received timestamp"]),
            ("Customer", ["Does not know which documents are needed (INT-05, simulated)",
                          f"Waiting for documents is {f1('dec_docs_wait')}% of accepted-loan time",
                          "New credit applicants complete first time less often than limit-raise customers"]),
            ("People", ["RC-06 File passes between several validators",
                        f"Median {float(m['ho::median_staff_per_case']):.0f} staff per case; context lost at each handoff",
                        f"Staff work rises {f1('staff_work_min_0_loops')} → {f1('staff_work_min_1_loop')} min per case with one loop"]),
            ("Measurement", ["RC-08 Missing-document reason not captured",
                             "First-time-complete rate not tracked; it fell during 2016",
                             "No feedback to front office on incomplete files"]),
        ],
        "04_fishbone_incomplete_files")


def to_be_bpmn() -> None:
    m = _metrics()
    f1 = lambda k: f"{float(m[k]):.1f}"  # noqa: E731
    kb = pd.read_csv(KPI / "kpi_baseline.csv").set_index("kpi")
    seg = pd.read_csv(KPI / "kpi_by_segment.csv").set_index("segment")
    curve = pd.read_csv(EVIDENCE / "h03_return_curve.csv").set_index("day")
    hs = pd.read_csv(EVIDENCE / "h04_handoffs.csv")
    GREEN_F, GREEN_S = "#E8F6EF", "#1E8449"

    W = 2100
    heights = {"Customer": 150, "System": 230, "Loan Officer": 150, "Validator": 150, "Fraud team": 110}
    LY = 100
    H = LY + sum(heights.values()) + 30 + 30 + 100 + 20
    d = Drawio("To-be BPMN: Loan origination", W, H)
    d.box(20, 16, W - 40, 44, "To-be process: online consumer loan origination (Meridian Consumer Finance), recommended Option B",
          fill=NAVY, stroke=NAVY, font="#FFFFFF", size=17, bold=True, rounded=False)
    d.box(20, 62, W - 40, 24, "Green = new or changed step (TB-xx). White = unchanged. Targets and benchmarks are values the "
          "2016 process already achieves for some cases (scripts 02-04). Fraud and credit controls unchanged.",
          fill="#FFFFFF", stroke="#FFFFFF", size=10, rounded=False)
    ys, y = {}, LY
    for name, h in heights.items():
        ys[name] = y
        d.shape("lane", 20, y, 40, h, name, fill=LIGHT, stroke=GREY, font=NAVY, size=12, sw=1, bold=True)
        d.shape("lane", 60, y, W - 80, h, "", fill="#FFFFFF", stroke="#C8D0D8", sw=1)
        y += h

    def mid(lane, h):
        return ys[lane] + (heights[lane] - h) / 2

    def new(x, yy, w, h, text):
        return d.shape("task", x, yy, w, h, text, fill=GREEN_F, stroke=GREEN_S, font="#14532D")

    sys_top, sys_low = ys["System"] + 22, ys["System"] + 140
    s0 = d.shape("start", 90, mid("Customer", 36), 36, 36, "Needs a loan")
    c_apply = new(150, mid("Customer", 64), 160, 64, "Apply: guided online form<br>with document checklist")
    c_sign = new(880, mid("Customer", 64), 170, 64, "E-sign offer and upload<br>documents in portal")
    c_up = new(1440, mid("Customer", 64), 160, 64, "Upload missing items<br>(list shown in portal)")

    sy_reg = new(340, mid("System", 64), 150, 64, "Register application;<br>send checklist")
    sy_send = new(690, mid("System", 64), 160, 64, "Send digital offer<br>(e-sign link);<br>post on request")
    gw1 = d.shape("gateway", 1080, sys_top + 8, 56, 56)
    d.box(1040, ys["System"] + 2, 140, 26, "Signed and<br>returned?", fill="#FFFFFF", stroke="#FFFFFF", font=NAVY, size=9)
    sy_pre = new(1180, sys_top, 150, 70, "Automated<br>completeness<br>pre-check")
    gw2 = d.shape("gateway", 1370, sys_top + 8, 56, 56)
    d.box(1330, ys["System"] + 2, 140, 26, "All required<br>items?", fill="#FFFFFF", stroke="#FFFFFF", font=NAVY, size=9)
    sy_miss = new(1460, sys_top, 160, 70, "Send missing-items list<br>(reason codes)")
    sy_rem = new(1180, sys_low, 150, 66, "Reminders day 3/7/14<br>(e-mail / SMS,<br>consent checked)")
    sy_note = new(1460, sys_low, 160, 66, "Pre-cancel notice day 25;<br>extension on request")
    e_canc = d.shape("end", 1680, sys_low + 15, 36, 36, "Cancelled", sw=3.5, stroke=RED)
    sy_pend = d.shape("task", 1860, sys_top, 140, 64, "Accept: O_Accepted,<br>A_Pending")
    e_pend = d.shape("end", 2030, sys_top + 14, 36, 36, "Loan", sw=3.5)

    lo_comp = new(340, mid("Loan Officer", 70), 160, 70, "Complete application;<br>online: same-day<br>call-back")
    lo_off = d.shape("task", 540, mid("Loan Officer", 64), 130, 64, "Create offer(s)")
    lo_call = new(1180, mid("Loan Officer", 70), 170, 70, "Targeted follow-up call<br>risk-ranked queue,<br>from day 7")

    v_val = new(1640, mid("Validator", 64), 160, 64, "Validate file<br>(one named case owner)")
    gw3 = d.shape("gateway", 1860, mid("Validator", 56), 56, 56)
    d.box(1820, ys["Validator"] + 4, 140, 26, "Approve?", fill="#FFFFFF", stroke="#FFFFFF", font=NAVY, size=9)
    v_deny = d.shape("task", 1950, ys["Validator"] + 90, 110, 46, "A_Denied")
    fr = d.shape("task", 1640, mid("Fraud team", 56), 160, 56, "Assess potential fraud<br>(unchanged control)")

    for a, b, lab, dash in [
        (s0, c_apply, "", False), (c_apply, sy_reg, "", False), (sy_reg, lo_comp, "", False),
        (lo_comp, lo_off, "", False), (lo_off, sy_send, "", False), (sy_send, c_sign, "", False),
        (c_sign, gw1, "", False), (gw1, sy_pre, "yes", False), (gw1, sy_rem, "not yet", False),
        (sy_rem, lo_call, "day 7+", False), (lo_call, sy_note, "", False), (sy_note, e_canc, "day 30", False),
        (sy_pre, gw2, "", False), (gw2, sy_miss, "no", False), (sy_miss, c_up, "", False),
        (c_up, sy_pre, "re-check", False), (gw2, v_val, "yes", False), (v_val, gw3, "", False),
        (gw3, sy_pend, "yes", False), (sy_pend, e_pend, "", False), (gw3, v_deny, "no", False),
        (v_val, fr, "flag", True),
    ]:
        d.arrow(a, b, label=lab, dashed=dash)

    def tag(x, yy, t):
        d.shape("marker", x, yy, 46, 22, t, fill=GREEN_S, stroke=GREEN_S, font="#FFFFFF", size=9, bold=True)

    tag(286, ys["Customer"] + 34, "TB-02"); tag(1026, ys["Customer"] + 34, "TB-01")
    tag(476, ys["Loan Officer"] + 30, "TB-05"); tag(1326, ys["Loan Officer"] + 30, "TB-03")
    tag(1306, sys_top - 10, "TB-02"); tag(1596, sys_top - 10, "TB-06"); tag(1306, sys_low - 10, "TB-03")
    tag(1776, ys["Validator"] + 30, "TB-04"); tag(826, ys["System"] + 50, "TB-01")

    py = LY + sum(heights.values()) + 30
    d.box(20, py, W - 40, 26, "Changes (TB-xx), the gap they close and the benchmark the 2016 process already achieves",
          fill=GREEN_S, stroke=GREEN_S, font="#FFFFFF", size=12, bold=True, rounded=False)
    q0 = hs.query("loops=='0'")
    notes = [
        f"<b>TB-01 Digital offer + e-signature by default.</b> GAP-01. Online-only offers come back in "
        f"{f1('median_days_to_return_online')} days vs {f1('median_days_to_return_mail')} for mail, with the same acceptance.",
        f"<b>TB-02 Checklist, upload portal, automated pre-check.</b> GAP-04/05. First-time-complete "
        f"{kb.loc['KPI-05 First-time-complete rate %', 'baseline']:.1f}%; best month "
        f"{kb.loc['KPI-05 First-time-complete rate %', 'best_month_value']:.1f}%; limit raise "
        f"{seg.loc['Limit raise', 'KPI-05 First-time-complete rate %']:.1f}%.",
        f"<b>TB-03 Reminder cadence + risk-ranked call + pre-cancel notice.</b> GAP-02/03. "
        f"{int(curve.loc[14, 'cases_not_yet_returned']):,} offers still out at day 14; "
        f"{curve.loc[14, 'pct_eventually_returned']:.1f}% of them still return.",
        f"<b>TB-04 One named case owner.</b> GAP-07. Accepted loans with no loop: "
        f"{q0[q0.staff_band == '1-4'].median_cycle_days.iat[0]:.2f} days with 1-4 staff vs "
        f"{q0[q0.staff_band == '9+'].median_cycle_days.iat[0]:.2f} with 9+.",
        f"<b>TB-05 Online fast-track (same-day call-back).</b> GAP-08. New credit conversion "
        f"{f1('pct_accepted_online_new_credit')}% online vs {f1('pct_accepted_staff_new_credit')}% staff-created.",
        "<b>TB-06 Missing-items list with reason codes</b>, sent to the customer and visible to the contact center. "
        "GAP-05. Replaces repeated phone chasing.",
        "<b>TB-07 Data and MI.</b> GAP-09. Document-received time, missing-item codes, contact outcomes, cancellation "
        "reason; KPI dashboard and offer-age alerts.",
    ]
    nw = (W - 40 - 6 * 8) / 7
    for k, t in enumerate(notes):
        d.box(20 + k * (nw + 8), py + 32, nw, 100, t, fill=GREEN_F, stroke="#A9DFBF", font="#1B2631", size=10,
              align="left", rounded=False)
    d.save(OUT / "05_to_be_bpmn.drawio")
    d.render_png(ROOT / "docs" / "img" / "to_be_bpmn.png")


if __name__ == "__main__":
    sipoc()
    as_is_bpmn()
    fishbones()
    to_be_bpmn()
