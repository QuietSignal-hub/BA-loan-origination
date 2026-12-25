"""
03_kpi_baseline.py: KPI baseline for the as-is loan origination process (KPI-01 to KPI-09 in the charter).

Writes data/processed/kpi/
  kpi_baseline.csv     one row per KPI: definition, value, numerator/denominator, best month (benchmark)
  kpi_by_month.csv     KPIs by month of application start
  kpi_by_segment.csv   KPIs by origin, application type, first offer channel, loan goal
Denominators use closed cases (98 cases open at extract are excluded, assumption A-02) unless stated.
Run after 02_process_mining.py.
"""

from __future__ import annotations

import pandas as pd

from lo_common import KPI, PROCESSED, save


def kpis(c: pd.DataFrame, o: pd.DataFrame) -> dict:
    """Return KPI values for a slice of cases (c) and their offers (o)."""
    closed = c[c["closed"]]
    sent_cases = c[c["t_first_offer_sent"].notna()]
    sent_offers = o[o["sent_channel"].notna()]
    val = c[c["validated"]]
    cyc = closed["cycle_days"]
    return {
        "cases": len(c),
        "KPI-01 Conversion rate %": 100 * (closed["outcome_activity"] == "A_Pending").mean(),
        "KPI-02 Cancellation rate %": 100 * (closed["outcome_activity"] == "A_Cancelled").mean(),
        "KPI-03 Offer return rate %": 100 * sent_cases["offer_returned"].mean(),
        "KPI-04 Offer acceptance rate %": 100 * (sent_offers["final_offer_status"] == "O_Accepted").mean(),
        "KPI-05 First-time-complete rate %": 100 * (val["n_incomplete"] == 0).mean(),
        "KPI-06 Cycle time median (days)": cyc.median(),
        "KPI-06 Cycle time P90 (days)": cyc.quantile(.9),
        "KPI-07 Time to first offer median (days)": c["days_to_first_offer"].median(),
        "KPI-08 Touches per case median": closed["touches"].median(),
        "KPI-09 Work share of cycle time %": 100 * (closed["work_minutes"].sum() / 1440) / cyc.sum(),
        "Cases with incomplete loop %": 100 * (c["n_incomplete"] > 0).mean(),
        "Denial rate %": 100 * (closed["outcome_activity"] == "A_Denied").mean(),
        "Cycle time median, accepted loans (days)":
            closed.loc[closed["outcome_activity"] == "A_Pending", "cycle_days"].median(),
        "Staff work minutes per case (mean)": closed["work_minutes"].mean(),
    }


DEFINITIONS = {
    "KPI-01 Conversion rate %": ("Closed cases ending in A_Pending ÷ closed cases", "OBJ-01", "higher"),
    "KPI-02 Cancellation rate %": ("Closed cases ending in A_Cancelled ÷ closed cases", "OBJ-02", "lower"),
    "KPI-03 Offer return rate %": ("Cases with ≥1 O_Returned ÷ cases with ≥1 offer sent", "OBJ-02", "higher"),
    "KPI-04 Offer acceptance rate %": ("Offers whose final status is O_Accepted ÷ offers sent", "OBJ-01", "higher"),
    "KPI-05 First-time-complete rate %": ("Validated cases with no A_Incomplete ÷ validated cases", "OBJ-03", "higher"),
    "KPI-06 Cycle time median (days)": ("Application created → A_Pending / A_Denied / A_Cancelled, closed cases", "OBJ-04", "lower"),
    "KPI-06 Cycle time P90 (days)": ("90th percentile of the same", "OBJ-04", "lower"),
    "KPI-07 Time to first offer median (days)": ("Application created → first O_Sent", "OBJ-04", "lower"),
    "KPI-08 Touches per case median": ("Staff work sessions (start or resume of a W_ item, excl. User_1) per closed case", "OBJ-05", "lower"),
    "KPI-09 Work share of cycle time %": ("Total staff work time ÷ total cycle time, closed cases", "OBJ-04, OBJ-05", "higher"),
    "Cases with incomplete loop %": ("Cases with ≥1 A_Incomplete ÷ all cases", "OBJ-03", "lower"),
    "Denial rate %": ("Closed cases ending in A_Denied ÷ closed cases", "context", "n/a"),
    "Cycle time median, accepted loans (days)": ("Created → A_Pending", "OBJ-04", "lower"),
    "Staff work minutes per case (mean)": ("Sum of staff work-session minutes per closed case", "OBJ-05", "lower"),
}


def main() -> None:
    c = pd.read_parquet(PROCESSED / "case_metrics.parquet")
    o = pd.read_parquet(PROCESSED / "offers.parquet")
    c["start_month"] = c["case_start"].dt.strftime("%Y-%m")

    base = kpis(c, o)

    by_month = []
    for m, g in c.groupby("start_month"):
        by_month.append({"month": m, **kpis(g, o[o["case_id"].isin(g.index)])})
    bm = pd.DataFrame(by_month)
    # December cases have the least follow-up time before the 1 Feb 2017 extract; flag it
    bm["note"] = bm["month"].map(lambda m: "partial follow-up window" if m == "2016-12" else "")
    save(bm.round(2), KPI, "kpi_by_month")

    rows = []
    full = bm[bm["note"] == ""]
    for k, v in base.items():
        if k == "cases":
            continue
        d, obj, better = DEFINITIONS[k]
        if better == "higher":
            best = full.loc[full[k].idxmax()]
        elif better == "lower":
            best = full.loc[full[k].idxmin()]
        else:
            best = None
        rows.append({
            "kpi": k, "definition": d, "objective": obj, "better": better, "baseline": round(v, 2),
            "best_month": best["month"] if best is not None else "",
            "best_month_value": round(best[k], 2) if best is not None else None,
            "worst_month_value": round((full[k].min() if better == "higher" else full[k].max()), 2)
            if best is not None else None,
        })
    save(pd.DataFrame(rows), KPI, "kpi_baseline")

    seg_rows = []
    goals = c["LoanGoal"].value_counts().head(5).index
    for dim in ["origin", "ApplicationType", "first_offer_channel", "LoanGoal"]:
        for val, g in c.groupby(dim):
            if dim == "LoanGoal" and val not in goals:
                continue
            seg_rows.append({"dimension": dim, "segment": val, **kpis(g, o[o["case_id"].isin(g.index)])})
    save(pd.DataFrame(seg_rows).round(2), KPI, "kpi_by_segment")

    for k, v in base.items():
        print(f"{k:45s} {v:,.2f}")


if __name__ == "__main__":
    main()
