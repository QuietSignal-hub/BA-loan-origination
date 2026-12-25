"""
05_benefits_model.py: Costs (Phase 3) and benefits (Phase 5) of the solution options.

Phase 3 part (this version): option costing.
  Inputs  data/assumptions/cost_assumptions.csv     SIMULATED cost inputs (low / base / high), see docs/assumptions.md
          data/assumptions/option_components.csv    effort estimate per component (person-days)
          data/assumptions/option_parameters.csv    teams, training hours, which run-cost items apply
          data/processed/...                        REAL volume drivers from the event log (offers, reminders, staff)
  Outputs data/processed/options/
          volume_drivers.csv         annual volumes that drive run cost (from the 2016 log)
          option_costs.csv           one-time, annual run and 3-year cost per option x scenario
          option_run_cost_detail.csv run-cost lines per option (base scenario)
          option_scoring.csv         weighted evaluation of the options (scores from option_scores.csv)

Phase 5 part: benefits, cash flow, ROI and sensitivity for the recommended Option B.
  Inputs  data/assumptions/benefit_assumptions.csv  SIMULATED benefit inputs (pessimistic / base / optimistic)
          data/processed/{kpi,evidence,mining}/      REAL baselines and data-anchored targets
  Outputs data/processed/benefits/
          inputs.csv          every model input per scenario, with source (real / data-anchored / simulated)
          summary.csv         annual benefits, 3-year benefits and costs, NPV, ROI, payback per scenario
          cashflow_base.csv   36-month cash flow, base scenario
          kpi_targets.csv     to-be KPI targets (base) vs baseline
          tornado.csv         one-at-a-time sensitivity of 3-year NPV
          grid_npv.csv        two-way sensitivity: offer-return uplift x contribution margin
          breakeven.csv       offer-return uplift needed for NPV = 0
          horizon.csv         Option A vs B vs increment over 3 and 5 years

Cost and benefit inputs are simulated for portfolio purposes; volumes, baselines and targets are real.
Run after 02-04.
"""

from __future__ import annotations

import pandas as pd

import math

from lo_common import EVIDENCE, KPI, MINING, PROCESSED, ROOT, save

ASSUMP = ROOT / "data" / "assumptions"
OPTIONS = PROCESSED / "options"
SCENARIOS = ["low", "base", "high"]
YEARS = 3
BENEFITS = PROCESSED / "benefits"
MONTHS = 36
BUILD_MONTHS = 5                         # sprints 1-11 = 22 weeks (doc 09)
GO_LIVE_WEEK = {"R1": 4, "R2": 10, "R3": 22}   # end of sprint 2, 5 and 11 (doc 09)
# Benefit scenario -> which target / simulated column / cost scenario it uses
SCEN = {"Pessimistic": ("low", "pessimistic", "high"),
        "Base": ("base", "base", "base"),
        "Optimistic": ("high", "optimistic", "low")}


def volume_drivers() -> pd.DataFrame:
    o = pd.read_parquet(PROCESSED / "offers.parquet")
    c = pd.read_parquet(PROCESSED / "case_metrics.parquet")
    curve = pd.read_csv(EVIDENCE / "h03_return_curve.csv").set_index("day")["cases_not_yet_returned"]
    role = pd.read_csv(MINING / "role_overlap.csv").set_index("metric")["value"]
    reminder_days = [3, 7, 14, 25]  # BRULE-03 / BRULE-05 cadence; volumes assume 2016 return behaviour
    rows = [
        ("applications_per_year", len(c), "cases in 2016 log"),
        ("offers_created_per_year", len(o), "O_Create Offer events"),
        ("offers_sent_per_year", int(o["sent_channel"].notna().sum()), "offers with an O_Sent event"),
        ("reminders_per_year", int(sum(curve[d] for d in reminder_days)),
         "applications with offer still not returned at day 3, 7, 14 and 25 (h03_return_curve.csv)"),
        ("staff_to_train", int(role["staff_users_with_work_sessions"]), "staff with work sessions in the log"),
    ]
    return pd.DataFrame(rows, columns=["driver", "value", "source"])


def option_costs(vol: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    a = pd.read_csv(ASSUMP / "cost_assumptions.csv").set_index("id")
    comp = pd.read_csv(ASSUMP / "option_components.csv")
    par = pd.read_csv(ASSUMP / "option_parameters.csv").set_index("option")
    v = vol.set_index("driver")["value"]

    rows, detail = [], []
    for opt, p in par.iterrows():
        pdays = comp.loc[comp["option"] == opt, "person_days"].sum()
        for sc in SCENARIOS:
            g = lambda k: float(a.loc[k, sc])  # noqa: E731
            build = pdays * g("A-20")
            contingency = build * g("A-21") / 100
            training = v["staff_to_train"] * p["training_hours_per_staff"] * g("A-27")
            run = {"Support and maintenance": build * g(p["support_param"]) / 100}
            if p["has_esign"]:
                run["E-signature envelopes"] = v["offers_sent_per_year"] * g("A-29") / 100 * g("A-22")
            if p["has_sms"]:
                run["SMS reminders"] = v["reminders_per_year"] * g("A-30") / 100 * g("A-23")
            if p["has_portal"]:
                run["Portal and document storage hosting"] = g("A-24")
            if p["has_subscription"]:
                run["Platform subscription"] = g("A-26")
            annual = sum(run.values())
            one_time = build + contingency + training
            # Duration: optimistic (low-cost) scenario uses the high capacity value, and vice versa
            cap = float(a.loc["A-28", {"low": "high", "base": "base", "high": "low"}[sc]])
            sprints = pdays / (cap * p["scrum_teams"])
            rows.append({
                "option": opt, "name": p["name"], "scenario": sc, "person_days": int(pdays),
                "build_cost": round(build), "contingency": round(contingency), "training_cost": round(training),
                "one_time_cost": round(one_time), "annual_run_cost": round(annual),
                f"cost_{YEARS}yr": round(one_time + YEARS * annual),
                "sprints": round(sprints, 1), "build_months": round(sprints * 14 / 30.4, 1),
                "elapsed_months": round(p["lead_time_months"] + sprints * 14 / 30.4, 1),
            })
            if sc == "base":
                detail += [{"option": opt, "item": k, "annual_cost_base": round(val)} for k, val in run.items()]
    return pd.DataFrame(rows), pd.DataFrame(detail)


def option_scoring() -> pd.DataFrame:
    """Weighted scoring of the options. Scores are BA judgment (1 = poor, 5 = strong), documented with rationale."""
    sc = pd.read_csv(ASSUMP / "option_scores.csv")
    out = sc[["criterion", "weight_pct", "A", "B", "C"]].copy()
    total = {"criterion": "Weighted total (out of 5)", "weight_pct": sc["weight_pct"].sum()}
    for o in ["A", "B", "C"]:
        total[o] = round((sc[o] * sc["weight_pct"]).sum() / 100, 2)
    return pd.concat([out, pd.DataFrame([total])], ignore_index=True)


# =========================================================================== Phase 5: benefits
def benefit_start_month(week: int) -> int:
    """Benefits start in the month after go-live."""
    return math.ceil(week / (52 / 12)) + 1


def real_inputs() -> dict:
    """Baselines and data-anchored targets from the event log (not simulated)."""
    f = pd.read_csv(MINING / "funnel.csv").set_index("stage")
    kb = pd.read_csv(KPI / "kpi_baseline.csv").set_index("kpi")
    seg = pd.read_csv(KPI / "kpi_by_segment.csv").set_index("segment")
    curve = pd.read_csv(EVIDENCE / "h03_return_curve.csv").set_index("day")
    h1 = pd.read_csv(EVIDENCE / "h01_incomplete_loops.csv").set_index("incomplete_loops")
    o = pd.read_parquet(PROCESSED / "offers.parquet")
    c = pd.read_parquet(PROCESSED / "case_metrics.parquet")
    closed = c[c["closed"]]
    ret = c[c["offer_returned"]]
    base0 = h1.loc["0", "mean_staff_work_min"]
    drop = pd.read_csv(MINING / "dropoff_cancelled_by_stage.csv").set_index("loss_stage")
    excess_min = sum((h1.loc[k, "mean_staff_work_min"] - base0) * h1.loc[k, "cases"] for k in h1.index if k != "0")
    k03 = kb.loc["KPI-03 Offer return rate %"]
    k05 = kb.loc["KPI-05 First-time-complete rate %"]
    acc = kb.loc["Cycle time median, accepted loans (days)"]
    return {
        "cases_offer_sent": (int(f.loc[[i for i in f.index if i.startswith("3 ")][0], "cases"]), "funnel.csv"),
        "closed_cases": (int(len(closed)), "case_metrics"),
        "accepted_loans": (int((closed["outcome_activity"] == "A_Pending").sum()), "case_metrics"),
        "cancelled": (int((closed["outcome_activity"] == "A_Cancelled").sum()), "case_metrics"),
        "kpi03_baseline_pct": (float(k03["baseline"]), "kpi_baseline.csv"),
        "kpi03_target_low_pct": (float(k03["best_month_value"]), "best full month 2016 (kpi_baseline.csv)"),
        "kpi03_target_high_pct": (float(seg.loc["Staff-created", "KPI-03 Offer return rate %"]), "staff-created segment (kpi_by_segment.csv)"),
        "late_return_accept_ratio": (round(float(curve.loc[14, "pct_eventually_accepted"] / curve.loc[14, "pct_eventually_returned"]), 4),
                                     "accepted / returned for offers still out at day 14 (h03_return_curve.csv)"),
        "cancelled_waiting_docs": (int(drop.loc["Waiting for missing documents", "cases"]), "dropoff_cancelled_by_stage.csv"),
        "returned_accept_ratio": (round(float((ret["outcome_activity"] == "A_Pending").mean()), 4), "accepted share of returned cases (case_metrics)"),
        "returned_then_cancelled_pct": (round(100 * float((ret["outcome_activity"] == "A_Cancelled").mean()), 2), "case_metrics"),
        "avg_offered_amount_accepted_eur": (round(float(o.loc[o["final_offer_status"] == "O_Accepted", "OfferedAmount"].mean()), 2), "offers.parquet"),
        "kpi05_baseline_pct": (float(k05["baseline"]), "kpi_baseline.csv"),
        "kpi05_target_low_pct": (float(k05["best_month_value"]), "best full month 2016 (kpi_baseline.csv)"),
        "kpi05_target_high_pct": (float(seg.loc["Limit raise", "KPI-05 First-time-complete rate %"]), "limit-raise segment (kpi_by_segment.csv)"),
        "excess_loop_staff_hours": (round(float(excess_min) / 60, 1), "extra staff minutes in looped cases vs no-loop cases (h01_incomplete_loops.csv)"),
        "cycle_accepted_baseline_days": (float(acc["baseline"]), "kpi_baseline.csv"),
        "cycle_accepted_target_low_days": (float(acc["best_month_value"]), "best full month 2016"),
        "cycle_accepted_target_high_days": (float(h1.loc["0", "median_cycle_days_accepted"]), "accepted loans with no incomplete loop (h01)"),
    }


def scenario_inputs(costs: pd.DataFrame) -> dict[str, dict]:
    real = real_inputs()
    ba = pd.read_csv(ASSUMP / "benefit_assumptions.csv").set_index("id")
    ca = pd.read_csv(ASSUMP / "cost_assumptions.csv").set_index("id")
    out = {}
    for sc, (tgt, sim, cost_sc) in SCEN.items():
        d = {k: v for k, (v, _) in real.items()}
        lo, hi = d["kpi03_target_low_pct"], d["kpi03_target_high_pct"]
        d["kpi03_target_pct"] = {"low": lo, "base": round((lo + hi) / 2, 2), "high": hi}[tgt]
        lo, hi = d["kpi05_target_low_pct"], d["kpi05_target_high_pct"]
        d["kpi05_target_pct"] = {"low": lo, "base": round((lo + hi) / 2, 2), "high": hi}[tgt]
        lo, hi = d["cycle_accepted_target_low_days"], d["cycle_accepted_target_high_days"]
        d["cycle_accepted_target_days"] = {"low": lo, "base": round((lo + hi) / 2, 2), "high": hi}[tgt]
        d["contribution_pct"] = float(ba.loc["A-40", sim])
        d["payout_pct"] = float(ba.loc["A-41", sim])
        d["discount_rate_pct"] = float(ba.loc["A-42", sim])
        d["ramp_months"] = int(ba.loc["A-43", sim])
        d["r1_share_return_pct"] = float(ba.loc["A-44", sim])
        d["r1_share_loop_pct"] = float(ba.loc["A-45", sim])
        d["staff_cost_eur_h"] = float(ca.loc["A-27", {"pessimistic": "low", "base": "base", "optimistic": "high"}[sim]])
        row = costs[(costs["option"] == "B") & (costs["scenario"] == cost_sc)].iloc[0]
        d["one_time_cost_eur"] = float(row["one_time_cost"])
        d["annual_run_cost_eur"] = float(row["annual_run_cost"])
        out[sc] = d
    return out


def ramp(m: int, start: int, months: int) -> float:
    return 0.0 if m < start else min(1.0, (m - start + 1) / months)


def run_model(d: dict, months: int = MONTHS) -> tuple[dict, pd.DataFrame]:
    add_returns = (d["kpi03_target_pct"] - d["kpi03_baseline_pct"]) / 100 * d["cases_offer_sent"]
    add_accepted = add_returns * d["late_return_accept_ratio"]
    add_paid = add_accepted * d["payout_pct"] / 100
    rev_annual = add_paid * d["avg_offered_amount_accepted_eur"] * d["contribution_pct"] / 100
    loop_share = (d["kpi05_target_pct"] - d["kpi05_baseline_pct"]) / (100 - d["kpi05_baseline_pct"])
    hours = d["excess_loop_staff_hours"] * loop_share
    cap_annual = hours * d["staff_cost_eur_h"]
    # Lever 3: applications cancelled while waiting for documents, recovered in proportion to loops avoided
    docs_recovered = d["cancelled_waiting_docs"] * loop_share
    docs_accepted = docs_recovered * d["returned_accept_ratio"]
    docs_rev_annual = docs_accepted * d["payout_pct"] / 100 * d["avg_offered_amount_accepted_eur"] * d["contribution_pct"] / 100

    s1, s2, s3 = (benefit_start_month(GO_LIVE_WEEK[r]) for r in ["R1", "R2", "R3"])
    rm = (1 + d["discount_rate_pct"] / 100) ** (1 / 12) - 1
    rows, cum = [], 0.0
    for m in range(1, months + 1):
        fr = d["r1_share_return_pct"] / 100
        fl = d["r1_share_loop_pct"] / 100
        rev = rev_annual / 12 * (fr * ramp(m, s1, d["ramp_months"]) + (1 - fr) * ramp(m, s2, d["ramp_months"]))
        loop_ramp = fl * ramp(m, s1, d["ramp_months"]) + (1 - fl) * ramp(m, s3, d["ramp_months"])
        cap = cap_annual / 12 * loop_ramp
        rev += docs_rev_annual / 12 * loop_ramp
        bm = d.get("build_months", BUILD_MONTHS)
        one = d["one_time_cost_eur"] / bm if m <= bm else 0.0
        run = d["annual_run_cost_eur"] / 12 if m >= s2 else 0.0
        net = rev + cap - one - run
        cum += net
        rows.append({"month": m, "revenue_benefit": rev, "capacity_benefit": cap, "one_time_cost": one,
                     "run_cost": run, "net": net, "cumulative": cum, "discount_factor": 1 / (1 + rm) ** m})
    cf = pd.DataFrame(rows)
    benefits = cf["revenue_benefit"].sum() + cf["capacity_benefit"].sum()
    costs = cf["one_time_cost"].sum() + cf["run_cost"].sum()
    npv = float((cf["net"] * cf["discount_factor"]).sum())
    pay = cf.loc[cf["cumulative"] >= 0, "month"]
    res = {
        "additional_offer_returns_per_year": add_returns, "additional_accepted_loans_per_year": add_accepted,
        "additional_paid_out_loans_per_year": add_paid, "revenue_benefit_offer_return_per_year_eur": rev_annual,
        "doc_stage_cancellations_recovered_per_year": docs_recovered, "doc_stage_additional_accepted_per_year": docs_accepted,
        "revenue_benefit_doc_stage_per_year_eur": docs_rev_annual,
        "total_additional_accepted_per_year": add_accepted + docs_accepted, "revenue_benefit_per_year_eur": rev_annual + docs_rev_annual,
        "loop_cases_avoided_share_pct": 100 * loop_share, "staff_hours_saved_per_year": hours,
        "capacity_benefit_per_year_eur": cap_annual, "total_benefit_per_year_eur": rev_annual + docs_rev_annual + cap_annual,
        "benefits_3yr_eur": benefits, "revenue_benefits_3yr_eur": cf["revenue_benefit"].sum(),
        "costs_3yr_eur": costs, "net_3yr_eur": benefits - costs, "npv_3yr_eur": npv,
        "roi_3yr_pct": 100 * (benefits - costs) / costs,
        "roi_3yr_revenue_only_pct": 100 * (cf["revenue_benefit"].sum() - costs) / costs,
        "payback_month": int(pay.iloc[0]) if len(pay) else None,
        "benefit_start_month_r1": s1, "benefit_start_month_r2": s2, "benefit_start_month_r3": s3,
    }
    return res, cf


def kpi_targets(d: dict, r: dict) -> pd.DataFrame:
    closed = d["closed_cases"]
    k01_b = 100 * d["accepted_loans"] / closed
    k02_b = 100 * d["cancelled"] / closed
    k01_t = 100 * (d["accepted_loans"] + r["additional_accepted_loans_per_year"] + r["doc_stage_additional_accepted_per_year"]) / closed
    k02_t = 100 * (d["cancelled"] - r["additional_offer_returns_per_year"] * (1 - d["returned_then_cancelled_pct"] / 100)
                   - r["doc_stage_cancellations_recovered_per_year"]) / closed
    rows = [
        ("KPI-01 Conversion rate %", k01_b, k01_t, "Projected from additional accepted loans"),
        ("KPI-02 Cancellation rate %", k02_b, k02_t, "Projected: recovered returns no longer cancelled"),
        ("KPI-03 Offer return rate %", d["kpi03_baseline_pct"], d["kpi03_target_pct"], "Midpoint of best month and staff-created level"),
        ("KPI-05 First-time-complete rate %", d["kpi05_baseline_pct"], d["kpi05_target_pct"], "Midpoint of best month and limit-raise level"),
        ("Cycle time median, accepted loans (days)", d["cycle_accepted_baseline_days"], d["cycle_accepted_target_days"],
         "Midpoint of best month and no-loop accepted loans"),
    ]
    t = pd.DataFrame(rows, columns=["kpi", "baseline", "target_base", "basis"])
    t[["baseline", "target_base"]] = t[["baseline", "target_base"]].round(2)
    t["change"] = (t["target_base"] - t["baseline"]).round(2)
    return t


def sensitivity(inputs: dict) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    base = inputs["Base"]
    npv0 = run_model(base)[0]["npv_3yr_eur"]
    levers = ["kpi03_target_pct", "contribution_pct", "payout_pct", "kpi05_target_pct", "staff_cost_eur_h",
              "one_time_cost_eur", "annual_run_cost_eur", "ramp_months", "discount_rate_pct", "r1_share_return_pct"]
    rows = []
    for k in levers:
        lo = run_model({**base, k: inputs["Pessimistic"][k]})[0]["npv_3yr_eur"]
        hi = run_model({**base, k: inputs["Optimistic"][k]})[0]["npv_3yr_eur"]
        rows.append({"input": k, "pessimistic_value": inputs["Pessimistic"][k], "base_value": base[k],
                     "optimistic_value": inputs["Optimistic"][k], "npv_pessimistic": round(lo), "npv_base": round(npv0),
                     "npv_optimistic": round(hi), "swing": round(abs(hi - lo))})
    tornado = pd.DataFrame(rows).sort_values("swing", ascending=False)

    uplifts = [0.5, 1.0, 1.72, 2.5, 3.0, 4.0, 4.56, 5.0, 6.0, 7.4]
    margins = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5]
    grid = []
    for u in uplifts:
        row = {"kpi03_uplift_pts": u}
        for mg in margins:
            row[f"margin_{mg}%"] = round(run_model({**base, "kpi03_target_pct": base["kpi03_baseline_pct"] + u,
                                                    "contribution_pct": mg})[0]["npv_3yr_eur"])
        grid.append(row)
    grid = pd.DataFrame(grid)

    lo_u, hi_u = 0.0, 20.0
    for _ in range(60):
        mid = (lo_u + hi_u) / 2
        v = run_model({**base, "kpi03_target_pct": base["kpi03_baseline_pct"] + mid})[0]["npv_3yr_eur"]
        lo_u, hi_u = (mid, hi_u) if v < 0 else (lo_u, mid)
    be = pd.DataFrame([
        ("breakeven_kpi03_uplift_pts", round(hi_u, 2)),
        ("breakeven_kpi03_target_pct", round(base["kpi03_baseline_pct"] + hi_u, 2)),
        ("breakeven_additional_returns_per_year", round(hi_u / 100 * base["cases_offer_sent"])),
        ("base_kpi03_uplift_pts", round(base["kpi03_target_pct"] - base["kpi03_baseline_pct"], 2)),
        ("r1_expected_kpi03_uplift_pts", round((base["kpi03_target_pct"] - base["kpi03_baseline_pct"]) * base["r1_share_return_pct"] / 100, 2)),
        ("r1_expected_kpi03_pct", round(base["kpi03_baseline_pct"] + (base["kpi03_target_pct"] - base["kpi03_baseline_pct"]) * base["r1_share_return_pct"] / 100, 2)),
    ], columns=["metric", "value"])
    return tornado, grid, be


def benefits_main(costs: pd.DataFrame) -> None:
    inputs = scenario_inputs(costs)
    real = real_inputs()
    rows = []
    for k in inputs["Base"]:
        src = real[k][1] if k in real else ("data-anchored target" if "target" in k else "SIMULATED (assumptions)")
        rows.append({"input": k, **{sc: inputs[sc][k] for sc in SCEN}, "source": src})
    save(pd.DataFrame(rows), BENEFITS, "inputs")
    summ = []
    for sc, d in inputs.items():
        r, cf = run_model(d)
        summ.append({"scenario": sc, **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}})
        if sc == "Base":
            save(cf.round(2), BENEFITS, "cashflow_base")
            save(kpi_targets(d, r), BENEFITS, "kpi_targets")
    # Option A alone = Release 1 benefits only, Option A costs (base scenario), for the gate decision
    b = inputs["Base"]
    ca = costs[(costs["option"] == "A") & (costs["scenario"] == "base")].iloc[0]
    dA = {**b,
          "kpi03_target_pct": b["kpi03_baseline_pct"] + (b["kpi03_target_pct"] - b["kpi03_baseline_pct"]) * b["r1_share_return_pct"] / 100,
          "kpi05_target_pct": b["kpi05_baseline_pct"] + (b["kpi05_target_pct"] - b["kpi05_baseline_pct"]) * b["r1_share_loop_pct"] / 100,
          "r1_share_return_pct": 100.0, "r1_share_loop_pct": 100.0,
          "one_time_cost_eur": float(ca["one_time_cost"]), "annual_run_cost_eur": float(ca["annual_run_cost"]), "build_months": 2}
    rA, _ = run_model(dA)
    summ.append({"scenario": "Option A only (base)", **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in rA.items()}})
    rB = next(x for x in summ if x["scenario"] == "Base")
    summ.append({"scenario": "Increment B over A (base)",
                 **{k: round(rB[k] - rA[k], 2) for k in ["total_benefit_per_year_eur", "benefits_3yr_eur", "costs_3yr_eur",
                                                          "net_3yr_eur", "npv_3yr_eur"]}})
    save(pd.DataFrame(summ), BENEFITS, "summary")

    # Horizon view: does the R2/R3 build (B over A) pay back over 5 years?
    hz = []
    for label, d in [("Option B (base)", b), ("Option A only (base)", dA),
                     ("Option B (pessimistic)", inputs["Pessimistic"]),
                     ("Option A only (pessimistic)", {**dA, **{k: inputs["Pessimistic"][k] for k in
                      ["contribution_pct", "payout_pct", "discount_rate_pct", "ramp_months", "staff_cost_eur_h"]},
                      "kpi03_target_pct": b["kpi03_baseline_pct"] + (inputs["Pessimistic"]["kpi03_target_pct"] - b["kpi03_baseline_pct"]) * inputs["Pessimistic"]["r1_share_return_pct"] / 100,
                      "kpi05_target_pct": b["kpi05_baseline_pct"] + (inputs["Pessimistic"]["kpi05_target_pct"] - b["kpi05_baseline_pct"]) * inputs["Pessimistic"]["r1_share_loop_pct"] / 100,
                      "one_time_cost_eur": float(costs[(costs.option == "A") & (costs.scenario == "high")].iloc[0]["one_time_cost"]),
                      "annual_run_cost_eur": float(costs[(costs.option == "A") & (costs.scenario == "high")].iloc[0]["annual_run_cost"])})]:
        for yrs in (3, 5):
            r, _ = run_model(d, months=12 * yrs)
            hz.append({"case": label, "years": yrs, "benefits_eur": round(r["benefits_3yr_eur"]), "costs_eur": round(r["costs_3yr_eur"]),
                       "npv_eur": round(r["npv_3yr_eur"]), "roi_pct": round(r["roi_3yr_pct"], 1), "payback_month": r["payback_month"]})
    hz = pd.DataFrame(hz)
    for yrs in (3, 5):
        x = hz[hz.years == yrs].set_index("case")
        hz.loc[len(hz)] = {"case": "Increment B over A (base)", "years": yrs,
                           "benefits_eur": x.loc["Option B (base)", "benefits_eur"] - x.loc["Option A only (base)", "benefits_eur"],
                           "costs_eur": x.loc["Option B (base)", "costs_eur"] - x.loc["Option A only (base)", "costs_eur"],
                           "npv_eur": x.loc["Option B (base)", "npv_eur"] - x.loc["Option A only (base)", "npv_eur"],
                           "roi_pct": None, "payback_month": None}
    save(hz, BENEFITS, "horizon")
    print(hz.to_string(index=False))
    t, g, b = sensitivity(inputs)
    save(t, BENEFITS, "tornado"); save(g, BENEFITS, "grid_npv"); save(b, BENEFITS, "breakeven")
    print(pd.DataFrame(summ).T.to_string())
    print(t.to_string(index=False)); print(b.to_string(index=False))


def main() -> None:
    vol = volume_drivers()
    save(vol, OPTIONS, "volume_drivers")
    costs, detail = option_costs(vol)
    save(costs, OPTIONS, "option_costs")
    save(detail, OPTIONS, "option_run_cost_detail")
    save(option_scoring(), OPTIONS, "option_scoring")
    benefits_main(costs)



if __name__ == "__main__":
    main()
