"""
08_charts.py: Static charts for the BA documents (docs/img/*.png), drawn from the CSV outputs of scripts 02-04.

Palette: default validated categorical slots in fixed order (blue, orange, aqua, yellow), sequential blue for
ordered stages, grey for context. Static images carry direct labels in place of hover/table view.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from lo_common import CHARTS, EVIDENCE, KPI, MINING, PROCESSED  # noqa: E402

BEN = PROCESSED / "benefits"

S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#f2a600"
SEQ = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0f4a96"]   # ordinal blue, light -> dark (from step 250)
GREY, TEXT, TEXT2, GRID = "#c9c9c9", "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Helvetica Neue", "Arial", "DejaVu Sans"],
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": False,
    "figure.dpi": 160, "savefig.bbox": "tight", "text.color": TEXT,
})
SOURCE = "Source: BPI Challenge 2017 event log (4TU.ResearchData); client name fictional."
SOURCE_SIM = "Volumes real (BPI Challenge 2017); cost and benefit inputs simulated for portfolio purposes."


def finish(fig, ax, title, subtitle, name, source=None):
    x0 = ax.get_position().x0
    fig.text(x0, 1.07, title, fontsize=13, fontweight="bold", ha="left", transform=fig.transFigure)
    fig.text(x0, 1.0, subtitle, fontsize=9.5, color=TEXT2, ha="left", transform=fig.transFigure)
    fig.text(x0, -0.1, source or SOURCE, fontsize=7.5, color=TEXT2, ha="left", transform=fig.transFigure)
    CHARTS.mkdir(parents=True, exist_ok=True)
    fig.savefig(CHARTS / f"{name}.png", facecolor="white")
    plt.close(fig)
    print(f"wrote docs/img/{name}.png")


def funnel():
    f = pd.read_csv(MINING / "funnel.csv")
    fig, ax = plt.subplots(figsize=(8, 3.4))
    labels = [s.split(" ", 1)[1] for s in f["stage"]]
    y = range(len(f))[::-1]
    ax.barh(list(y), f["cases"], color=SEQ, height=0.55)
    for yi, (n, p, lost) in zip(y, zip(f["cases"], f["pct_of_created"], f["lost_from_previous"])):
        txt = f"{n:,}  ({p:.1f}%)" + (f"   −{lost:,}" if lost > 0 else "")
        ax.text(n + 300, yi, txt, va="center", fontsize=9, color=TEXT)
    ax.set_yticks(list(y)); ax.set_yticklabels(labels)
    ax.set_xlim(0, f["cases"].max() * 1.35); ax.set_xticks([])
    ax.spines["bottom"].set_visible(False); ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    finish(fig, ax, "Application funnel, 2016",
           f"Biggest loss: {f['lost_from_previous'].max():,} applications never return the offer", "funnel")


def cancel_timing():
    t = pd.read_csv(EVIDENCE / "h03_cancel_timing.csv")
    fig, ax = plt.subplots(figsize=(8, 3.4))
    colors = [S1 if "30-day" in b else GREY for b in t["band"]]
    ax.bar(range(len(t)), t["total"], color=colors, width=0.6)
    for i, (n, p) in enumerate(zip(t["total"], t["pct_of_cancelled"])):
        ax.text(i, n + 120, f"{n:,}\n{p:.1f}%", ha="center", fontsize=8.5, color=TEXT)
    ax.set_xticks(range(len(t))); ax.set_xticklabels([b.replace(" (30-day rule)", "\n30-day rule") for b in t["band"]],
                                                      fontsize=8.5)
    ax.set_xlabel("Days from last offer sent to cancellation"); ax.set_yticks([])
    ax.spines["left"].set_visible(False); ax.set_ylim(0, t["total"].max() * 1.25)
    finish(fig, ax, "When cancellations happen",
           f"{t.loc[t.band.str.contains('30-day'), 'pct_of_cancelled'].iat[0]:.1f}% of cancellations land 30 days after "
           "the last offer, done by the system account", "cancel_timing")


def return_curve():
    c = pd.read_csv(EVIDENCE / "h03_return_curve.csv")
    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.plot(c["day"], c["pct_of_all_returns_received_by_day"], color=S1, lw=2, marker="o", ms=4)
    ax.plot(c["day"], c["pct_eventually_returned"], color=S2, lw=2, marker="o", ms=4)
    ax.text(31.6, c["pct_of_all_returns_received_by_day"].iat[-1], "Share of all returns\nreceived by this day",
            color=TEXT, fontsize=8.5, va="center")
    ax.text(31.6, c["pct_eventually_returned"].iat[-1] + 4, "Chance a not-yet-returned\noffer still comes back",
            color=TEXT, fontsize=8.5, va="center")
    for d in [7, 14, 21]:
        v = c.loc[c.day == d, "pct_eventually_returned"].iat[0]
        ax.annotate(f"{v:.0f}%", (d, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
    ax.axvline(30, color=GREY, lw=1, ls="--")
    ax.text(30.4, 55, "auto-cancel at day 30", fontsize=8, color=TEXT2, rotation=90, va="center")
    ax.set_xlim(0, 40); ax.set_ylim(0, 108); ax.set_xlabel("Days since first offer sent"); ax.set_ylabel("%")
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    finish(fig, ax, "Offer returns slow down fast",
           f"{c.loc[c.day == 14, 'pct_of_all_returns_received_by_day'].iat[0]:.0f}% of returns arrive within 14 days; "
           f"an offer still out at day 21 has a {c.loc[c.day == 21, 'pct_eventually_returned'].iat[0]:.0f}% chance",
           "return_curve")


def loops():
    t = pd.read_csv(EVIDENCE / "h01_incomplete_loops.csv")
    fig, ax = plt.subplots(figsize=(7, 3.4))
    xl = [f"{k} loop{'' if k == '1' else 's'}\n{n:,} cases" for k, n in zip(t["incomplete_loops"].astype(str), t["cases"])]
    ax.bar(xl, t["median_cycle_days_accepted"], color=S1, width=0.5)
    for i, v in enumerate(t["median_cycle_days_accepted"]):
        ax.text(i, v + 0.5, f"{v:.1f} days", ha="center", fontsize=9)
    ax.tick_params(axis="x", length=0); ax.set_yticks([])
    ax.spines["left"].set_visible(False); ax.set_ylim(0, t["median_cycle_days_accepted"].max() * 1.2)
    finish(fig, ax, "Each incomplete-file loop adds days",
           "Median cycle time of accepted loans by incomplete-document loops (counts: all closed validated cases)", "loops_cycle_time")


def decomposition():
    d = pd.read_csv(EVIDENCE / "cycle_time_decomposition.csv")
    d = d[~d["segment"].str.startswith("Total")]
    cust = d.loc[d["owner"] == "Customer", "pct_of_cycle_time"].sum()
    names = ["Completion and offer\n(Meridian)", "Customer decides\nand signs offer", "Waiting for missing\ndocuments (customer)",
             "Validation and\ndecision (Meridian)"]
    fig, ax = plt.subplots(figsize=(9, 2.2))
    left = 0
    for p, n, col in zip(d["pct_of_cycle_time"], names, [S1, S2, S3, S4]):
        ax.barh(0, p, left=left, color=col, height=0.5, edgecolor="white", linewidth=2)
        ax.text(left + p / 2, 0.42, f"{p:.1f}%", ha="center", va="bottom", fontsize=10, fontweight="bold")
        ax.text(left + p / 2, -0.42, n, ha="center", va="top", fontsize=8.5, color=TEXT)
        left += p
    ax.set_xlim(0, 100); ax.set_ylim(-1.2, 1); ax.axis("off")
    finish(fig, ax, "Where an accepted loan's elapsed time goes",
           f"Share of total cycle time, accepted loans. {cust:.0f}% is time waiting on the customer", "cycle_decomposition")


def channel():
    t = pd.read_csv(EVIDENCE / "h02_channel_offers.csv")
    t = t[t["scope"] == "First offer in case"].set_index("channel")
    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.2))
    for ax, col, ttl, fmt in [(axes[0], "median_days_to_return", "Median days to return", "{:.1f} d"),
                              (axes[1], "pct_accepted", "Offer accepted (%)", "{:.1f}%")]:
        vals = t.loc[["mail and online", "online only"], col]
        ax.bar(["Mail and online", "Online only"], vals, color=[S1, S2], width=0.5)
        for i, v in enumerate(vals):
            ax.text(i, v * 1.03, fmt.format(v), ha="center", fontsize=9.5)
        ax.set_title(ttl, fontsize=10, color=TEXT2, loc="left"); ax.set_yticks([]); ax.spines["left"].set_visible(False)
        ax.set_ylim(0, vals.max() * 1.25)
    finish(fig, axes[0], "Online offers come back faster, and are accepted just as often",
           f"First offer per application: mail and online n={int(t.loc['mail and online','offers']):,}; "
           f"online only n={int(t.loc['online only','offers']):,}", "channel")


def ftc_trend():
    m = pd.read_csv(KPI / "kpi_by_month.csv")
    fig, ax = plt.subplots(figsize=(8, 3.2))
    ax.plot(pd.to_datetime(m["month"]).dt.strftime("%b"), m["KPI-05 First-time-complete rate %"], color=S1, lw=2, marker="o", ms=4)
    for i in [0, 2, len(m) - 1]:
        v = m["KPI-05 First-time-complete rate %"].iat[i]
        ax.annotate(f"{v:.1f}%", (i, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5)
    ax.set_ylim(0, 50); ax.set_ylabel("%"); ax.set_xlabel("Month application started (2016)")
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    finish(fig, ax, "Files complete first time: getting worse",
           "KPI-05 first-time-complete rate by start month (December has a shorter follow-up window)", "ftc_trend")


def origin():
    t = pd.read_csv(EVIDENCE / "h06_origin.csv")
    t = t[t["origin"].str.contains("New credit only")].set_index("origin")
    fig, ax = plt.subplots(figsize=(7.5, 3.2))
    metrics = [("pct_accepted", "Accepted loan"), ("pct_cancelled", "Cancelled"), ("pct_offer_returned", "Offer returned")]
    w = 0.36
    for j, (o, col) in enumerate([("Online form, New credit only", S1), ("Staff-created, New credit only", S2)]):
        vals = [t.loc[o, k] for k, _ in metrics]
        xs = [i + (j - 0.5) * (w + 0.02) for i in range(len(metrics))]
        ax.bar(xs, vals, width=w, color=col, label=o.replace(", New credit only", ""))
        for x, v in zip(xs, vals):
            ax.text(x, v + 1.5, f"{v:.1f}%", ha="center", fontsize=8.5)
    ax.set_xticks(range(len(metrics))); ax.set_xticklabels([l for _, l in metrics])
    ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.set_ylim(0, 95)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 0.98), ncol=2, fontsize=8.5)
    finish(fig, ax, "Staff-created applications convert better",
           "New credit applications only (like-for-like), % of cases", "origin")


def cashflow():
    cf = pd.read_csv(BEN / "cashflow_base.csv")
    summ = pd.read_csv(BEN / "summary.csv").set_index("scenario")
    pay = summ.loc["Base", "payback_month"]
    fig, ax = plt.subplots(figsize=(8, 3.4))
    ax.axhline(0, color=GREY, lw=1)
    ax.plot(cf["month"], cf["cumulative"] / 1000, color=S1, lw=2)
    ax.fill_between(cf["month"], cf["cumulative"] / 1000, 0, where=cf["cumulative"] < 0, color=S2, alpha=0.15)
    ax.fill_between(cf["month"], cf["cumulative"] / 1000, 0, where=cf["cumulative"] >= 0, color=S1, alpha=0.12)
    ax.axvline(pay, color=GREY, lw=1, ls="--")
    ax.text(pay + 0.4, cf["cumulative"].min() / 1000 * 0.9, f"payback month {int(pay)}", fontsize=8.5, color=TEXT2)
    end = cf["cumulative"].iat[-1] / 1000
    ax.annotate(f"€{end:,.0f}k", (36, end), textcoords="offset points", xytext=(4, 0), va="center", fontsize=9)
    ax.set_xlabel("Month"); ax.set_ylabel("€ thousand"); ax.set_xlim(1, 39)
    ax.yaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    finish(fig, ax, "Cumulative net cash flow, Option B (base case)",
           f"3-year NPV €{summ.loc['Base', 'npv_3yr_eur'] / 1000:,.0f}k; ROI {summ.loc['Base', 'roi_3yr_pct']:.1f}%",
           "cashflow", SOURCE_SIM)


def tornado():
    t = pd.read_csv(BEN / "tornado.csv").iloc[::-1]
    names = {"kpi03_target_pct": "Offer return target (KPI-03)", "contribution_pct": "Contribution margin",
             "annual_run_cost_eur": "Annual run cost", "one_time_cost_eur": "One-time cost", "payout_pct": "Payout rate",
             "kpi05_target_pct": "First-time-complete target", "discount_rate_pct": "Discount rate",
             "staff_cost_eur_h": "Staff cost per hour", "ramp_months": "Adoption ramp", "r1_share_return_pct": "R1 share of uplift"}
    base = t["npv_base"].iat[0] / 1000
    fig, ax = plt.subplots(figsize=(8, 3.8))
    y = range(len(t))
    lo, hi = t["npv_pessimistic"] / 1000, t["npv_optimistic"] / 1000
    ax.barh(list(y), lo - base, left=base, color=S2, height=0.55, label="Pessimistic value")
    ax.barh(list(y), hi - base, left=base, color=S1, height=0.55, label="Optimistic value")
    ax.axvline(base, color=TEXT2, lw=1)
    ax.set_yticks(list(y)); ax.set_yticklabels([names.get(i, i) for i in t["input"]], fontsize=8.5)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("3-year NPV (€ thousand)")
    ax.xaxis.grid(True, color=GRID, lw=0.8); ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=8.5)
    finish(fig, ax, "What drives the business case",
           f"3-year NPV when one input moves to its pessimistic or optimistic value (base €{base:,.0f}k)",
           "tornado", SOURCE_SIM)


if __name__ == "__main__":
    for f in [funnel, cancel_timing, return_curve, loops, decomposition, channel, ftc_trend, origin, cashflow, tornado]:
        f()
