"""
09_powerbi_export.py: Export a star-schema data model for the Power BI baseline dashboard (powerbi/data/*.csv).

Tables
  fact_case.csv            one row per application (grain for most KPIs)
  fact_offer.csv           one row per offer
  fact_work_item.csv       staff work per case and work item (sessions, minutes)
  dim_date.csv             calendar for case start dates
  dim_work_item.csv        work item -> lane
  kpi_targets.csv          KPI baseline vs benchmark (provisional target until the Phase 5 benefits case)
  variants_top25.csv, step_times.csv, funnel.csv, cycle_decomposition.csv, dropoff.csv   ready-made summary tables
Run after 02, 03 and 04.
"""

from __future__ import annotations

import pandas as pd

from lo_common import EVIDENCE, KPI, LANE, MINING, PROCESSED, ROOT

OUT = ROOT / "powerbi" / "data"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    c = pd.read_parquet(PROCESSED / "case_metrics.parquet")
    inc = pd.read_parquet(PROCESSED / "case_incomplete_days.parquet")
    c = c.join(inc)
    o = pd.read_parquet(PROCESSED / "offers.parquet")
    ws = pd.read_parquet(PROCESSED / "work_sessions.parquet")

    fc = c.reset_index()[[
        "case_id", "ApplicationType", "LoanGoal", "RequestedAmount", "origin", "case_start", "outcome_time",
        "outcome", "outcome_activity", "closed", "cycle_days", "days_to_first_offer", "days_offer_to_return",
        "days_return_to_decision", "n_offers", "first_offer_channel", "offer_returned", "validated", "n_incomplete",
        "incomplete_days", "n_followup_calls", "days_to_first_followup", "touches", "work_minutes", "n_staff",
        "handoffs", "loss_stage",
    ]].copy()
    fc["start_date"] = fc["case_start"].dt.tz_convert(None).dt.date
    fc["is_accepted"] = (fc["outcome_activity"] == "A_Pending").astype(int)
    fc["is_cancelled"] = (fc["outcome_activity"] == "A_Cancelled").astype(int)
    fc["is_denied"] = (fc["outcome_activity"] == "A_Denied").astype(int)
    fc["first_time_complete"] = ((fc["validated"]) & (fc["n_incomplete"] == 0)).astype(int)
    fc["incomplete_loops_band"] = fc["n_incomplete"].clip(upper=3).map(lambda x: "3+" if x == 3 else str(int(x)))
    for col in ["case_start", "outcome_time"]:
        fc[col] = fc[col].dt.tz_convert(None)
    fc.round({k: 4 for k in fc.select_dtypes("number").columns}).to_csv(OUT / "fact_case.csv", index=False)

    fo = o.copy()
    fo["channel"] = fo["sent_channel"].str.replace(r"O_Sent \((.*)\)", r"\1", regex=True).fillna("not sent")
    fo["is_returned"] = fo["offer_returned"].notna().astype(int)
    fo["is_accepted"] = (fo["final_offer_status"] == "O_Accepted").astype(int)
    fo["days_to_return"] = (fo["offer_returned"] - fo["offer_sent"]).dt.total_seconds() / 86400
    for col in ["offer_created", "offer_sent", "offer_returned"]:
        fo[col] = fo[col].dt.tz_convert(None)
    fo = fo.drop(columns=["sent_channel"])
    fo.round({k: 4 for k in fo.select_dtypes("number").columns}).to_csv(OUT / "fact_offer.csv", index=False)

    fw = (ws[ws["is_staff"]].groupby(["case_id", "work_item"])
          .agg(sessions=("minutes", "size"), work_minutes=("minutes", "sum"), staff=("resource", "nunique"))
          .reset_index())
    fw.round(3).to_csv(OUT / "fact_work_item.csv", index=False)
    pd.DataFrame({"work_item": list(LANE), "lane": list(LANE.values())}).to_csv(OUT / "dim_work_item.csv", index=False)

    d = pd.DataFrame({"date": pd.date_range("2016-01-01", "2017-02-01", freq="D")})
    d["year"], d["month_no"] = d["date"].dt.year, d["date"].dt.month
    d["month"], d["week_start"] = d["date"].dt.strftime("%Y-%m"), d["date"] - pd.to_timedelta(d["date"].dt.day_of_week, "D")
    d["weekday"] = d["date"].dt.day_name()
    d["date"] = d["date"].dt.date
    d.to_csv(OUT / "dim_date.csv", index=False)

    k = pd.read_csv(KPI / "kpi_baseline.csv")
    k["provisional_target"] = k["best_month_value"]
    k["target_basis"] = k["best_month"].fillna("").map(lambda m: f"Best full month 2016 ({m})" if m else "")
    k["target_status"] = "Benchmark (best full month 2016)"
    # Final targets from the benefits case (doc 12) override the best-month benchmark where available
    bt = PROCESSED / "benefits" / "kpi_targets.csv"
    if bt.exists():
        t = pd.read_csv(bt).set_index("kpi")
        for kpi, r in t.iterrows():
            m = k["kpi"] == kpi
            k.loc[m, "provisional_target"] = r["target_base"]
            k.loc[m, "target_basis"] = r["basis"]
            k.loc[m, "target_status"] = "Final: benefits case base scenario (doc 12)"
    k.to_csv(OUT / "kpi_targets.csv", index=False)

    for src, name in [(MINING / "variants_top25.csv", "variants_top25"), (MINING / "step_times_days.csv", "step_times"),
                      (MINING / "funnel.csv", "funnel"), (EVIDENCE / "cycle_time_decomposition.csv", "cycle_decomposition"),
                      (MINING / "dropoff_cancelled_by_stage.csv", "dropoff"), (KPI / "kpi_by_month.csv", "kpi_by_month")]:
        pd.read_csv(src).to_csv(OUT / f"{name}.csv", index=False)
    print(f"wrote {len(list(OUT.glob('*.csv')))} tables to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
