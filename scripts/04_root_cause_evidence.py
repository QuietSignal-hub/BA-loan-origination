"""
04_root_cause_evidence.py: Test the engagement hypotheses H-01 to H-06 and build root-cause evidence.

Writes data/processed/evidence/
  hypothesis_summary.csv           one row per hypothesis with the headline metrics used for the verdict
  cycle_time_decomposition.csv     where the elapsed time of an accepted loan goes (internal vs customer wait)
  h01_incomplete_loops.csv         cycle time and outcome by number of incomplete loops
  h02_channel_offers.csv           return / acceptance / speed by offer channel (all and first offers)
  h02_channel_strata.csv           like-for-like comparison by application type x offered-amount quartile
  h03_return_curve.csv             chance an offer is still returned, given it has not been returned by day d
  h03_followup_landmark.csv        offers not returned by day L: called vs not called by day L
  h03_cancel_timing.csv            days from last offer sent to cancellation (auto-cancel rule)
  h04_weekly_load.csv              weekly returns vs internal decision time
  h04_handoffs.csv                 cycle time by number of staff, holding incomplete loops constant
  h05_offers.csv                   outcomes for 1 vs 2+ offers
  h06_origin.csv                   funnel and timings for online-form vs staff-created applications
Run after 02_process_mining.py.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from lo_common import ACT, CASE, EVIDENCE, PROCESSED, SYSTEM_USER, TS, RES, days, load_events, save


def pct(x) -> float:
    return round(100 * float(np.mean(x)), 1)


# --------------------------------------------------------------------------- time decomposition
def incomplete_days(ev: pd.DataFrame, c: pd.DataFrame) -> pd.Series:
    """Days each case spends in the incomplete state: A_Incomplete -> next A_Validating (or the outcome)."""
    a = ev[ev[ACT].isin(["A_Incomplete", "A_Validating"])].sort_values([CASE, TS])
    nxt_t = a.groupby(CASE)[TS].shift(-1)
    inc = a[a[ACT] == "A_Incomplete"].copy()
    end = nxt_t[inc.index].fillna(inc[CASE].map(c["outcome_time"]))
    inc["d"] = days(inc[TS], end)
    return inc.groupby(CASE)["d"].sum()


def decomposition(c: pd.DataFrame) -> pd.DataFrame:
    acc = c[c["outcome_activity"] == "A_Pending"].copy()
    parts = {
        "A Created -> first offer sent (Meridian: completion and offer)": acc["days_to_first_offer"],
        "B Offer sent -> offer returned (customer: decide and sign)": acc["days_offer_to_return"],
        "C Waiting for missing documents (customer: incomplete loop)": acc["incomplete_days"],
        "D Validation and decision, excluding C (Meridian)": acc["days_return_to_decision"] - acc["incomplete_days"],
    }
    total = acc["cycle_days"].sum()
    rows = [{"segment": k, "owner": "Customer" if "customer" in k else "Meridian",
             "total_days": round(v.sum(), 0), "pct_of_cycle_time": round(100 * v.sum() / total, 1),
             "median_days_per_case": round(v.median(), 2)} for k, v in parts.items()]
    rows.append({"segment": "Total, accepted loans", "owner": "",
                 "total_days": round(total, 0), "pct_of_cycle_time": 100.0,
                 "median_days_per_case": round(acc["cycle_days"].median(), 2)})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------- hypotheses
def h01(c: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    v = c[c["validated"] & c["closed"]].copy()
    v["loops"] = v["n_incomplete"].clip(upper=3).map(lambda x: "3+" if x == 3 else str(int(x)))
    v["val_phase_days"] = days(v["t_first_validation"], v["outcome_time"])
    rows = []
    for k, g in v.groupby("loops"):
        a = g[g["outcome_activity"] == "A_Pending"]
        rows.append({
            "incomplete_loops": k, "cases": len(g),
            "median_cycle_days_all": round(g["cycle_days"].median(), 2),
            "median_cycle_days_accepted": round(a["cycle_days"].median(), 2),
            "p90_cycle_days_accepted": round(a["cycle_days"].quantile(.9), 2),
            "median_validation_phase_days": round(g["val_phase_days"].median(), 2),
            "pct_validation_phase_waiting_docs": round(100 * g["incomplete_days"].sum() / g["val_phase_days"].sum(), 1),
            "mean_staff_work_min": round(g["work_minutes"].mean(), 1),
            "mean_touches": round(g["touches"].mean(), 1),
            "pct_accepted": pct(g["outcome_activity"] == "A_Pending"),
            "pct_cancelled": pct(g["outcome_activity"] == "A_Cancelled"),
            "pct_denied": pct(g["outcome_activity"] == "A_Denied"),
        })
    t = pd.DataFrame(rows)
    acc = c[c["outcome_activity"] == "A_Pending"]
    m = {
        "accepted_median_cycle_0_loops": t.loc[t.incomplete_loops == "0", "median_cycle_days_accepted"].iat[0],
        "accepted_median_cycle_1_loop": t.loc[t.incomplete_loops == "1", "median_cycle_days_accepted"].iat[0],
        "accepted_median_cycle_3plus_loops": t.loc[t.incomplete_loops == "3+", "median_cycle_days_accepted"].iat[0],
        "pct_accepted_cycle_time_in_incomplete_state": round(100 * acc["incomplete_days"].sum() / acc["cycle_days"].sum(), 1),
        "staff_work_min_0_loops": t.loc[t.incomplete_loops == "0", "mean_staff_work_min"].iat[0],
        "staff_work_min_1_loop": t.loc[t.incomplete_loops == "1", "mean_staff_work_min"].iat[0],
        "pct_validated_two_plus_loops": pct(c.loc[c["validated"], "n_incomplete"] >= 2),
    }
    return t, m


def h02(c: pd.DataFrame, o: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    s = o[o["sent_channel"].notna()].copy()
    s["channel"] = s["sent_channel"].str.replace(r"O_Sent \((.*)\)", r"\1", regex=True)
    s["returned"] = s["offer_returned"].notna()
    s["accepted"] = s["final_offer_status"] == "O_Accepted"
    s["days_to_return"] = days(s["offer_sent"], s["offer_returned"])
    s = s.join(c[["ApplicationType", "origin"]], on="case_id")

    def summ(df, label):
        g = df.groupby("channel")
        return pd.DataFrame({
            "scope": label, "offers": g.size(), "pct_returned": g["returned"].mean().mul(100).round(1),
            "pct_accepted": g["accepted"].mean().mul(100).round(1),
            "median_days_to_return": g["days_to_return"].median().round(2),
            "p90_days_to_return": g["days_to_return"].quantile(.9).round(2),
            "median_offered_amount": g["OfferedAmount"].median(),
            "mean_offer_seq_in_case": g["offer_seq_in_case"].mean().round(2),
        }).reset_index()

    first = s[s["offer_seq_in_case"] == 1]
    table = pd.concat([summ(s, "All offers sent"), summ(first, "First offer in case")])

    s["amount_quartile"] = pd.qcut(s["OfferedAmount"], 4, labels=["Q1 lowest", "Q2", "Q3", "Q4 highest"])
    st = (s.groupby(["ApplicationType", "amount_quartile", "channel"], observed=True)
          .agg(offers=("returned", "size"), pct_returned=("returned", "mean"), pct_accepted=("accepted", "mean"),
               median_days_to_return=("days_to_return", "median"))
          .reset_index())
    st[["pct_returned", "pct_accepted"]] = (100 * st[["pct_returned", "pct_accepted"]]).round(1)
    st["median_days_to_return"] = st["median_days_to_return"].round(2)

    # Like-for-like: mail rates re-weighted to the online-only offer mix
    w = st.pivot_table(index=["ApplicationType", "amount_quartile"], columns="channel",
                       values=["offers", "pct_accepted", "pct_returned", "median_days_to_return"], observed=True)
    wt = w[("offers", "online only")]
    adj = {k: float((w[(k, "mail and online")] * wt).sum() / wt.sum()) for k in
           ["pct_accepted", "pct_returned", "median_days_to_return"]}
    oo = {k: float((w[(k, "online only")] * wt).sum() / wt.sum()) for k in adj}
    tb = table.set_index(["scope", "channel"])
    m = {
        "offers_mail_and_online": int(tb.loc[("All offers sent", "mail and online"), "offers"]),
        "offers_online_only": int(tb.loc[("All offers sent", "online only"), "offers"]),
        "median_days_to_return_mail": tb.loc[("All offers sent", "mail and online"), "median_days_to_return"],
        "median_days_to_return_online": tb.loc[("All offers sent", "online only"), "median_days_to_return"],
        "first_offer_pct_accepted_mail": tb.loc[("First offer in case", "mail and online"), "pct_accepted"],
        "first_offer_pct_accepted_online": tb.loc[("First offer in case", "online only"), "pct_accepted"],
        "first_offer_pct_returned_mail": tb.loc[("First offer in case", "mail and online"), "pct_returned"],
        "first_offer_pct_returned_online": tb.loc[("First offer in case", "online only"), "pct_returned"],
        "like_for_like_pct_accepted_mail": round(adj["pct_accepted"], 1),
        "like_for_like_pct_accepted_online": round(oo["pct_accepted"], 1),
        "like_for_like_median_days_mail": round(adj["median_days_to_return"], 2),
        "like_for_like_median_days_online": round(oo["median_days_to_return"], 2),
        "pct_first_offers_mail_and_online": round(100 * tb.loc[("First offer in case", "mail and online"), "offers"]
                                                  / first.shape[0], 1),
    }
    return table, st, m


def h03(c: pd.DataFrame, ev: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict]:
    s = c[c["t_first_offer_sent"].notna()].copy()

    def at_risk(d):
        """Offers not yet returned and case still open d days after the first offer was sent."""
        r = s[s["days_offer_to_return"].isna() | (s["days_offer_to_return"] > d)]
        return r[~(r["closed"] & (r["outcome_time"] <= r["t_first_offer_sent"] + pd.Timedelta(days=d)))]

    curve = []
    for d in [0, 1, 2, 3, 5, 7, 10, 14, 21, 25, 28]:
        r = at_risk(d)
        curve.append({"day": d, "cases_not_yet_returned": len(r),
                      "pct_eventually_returned": pct(r["offer_returned"]),
                      "pct_eventually_accepted": pct(r["outcome_activity"] == "A_Pending")})
    curve = pd.DataFrame(curve)
    ret = s.loc[s["offer_returned"], "days_offer_to_return"]
    curve["pct_of_all_returns_received_by_day"] = curve["day"].map(lambda d: pct(ret <= d))

    land = []
    for L in [3, 5, 7, 10]:
        r = at_risk(L)
        called = r["days_to_first_followup"] <= L
        for flag, g in [("called by day L", r[called]), ("not called by day L", r[~called])]:
            land.append({"landmark_day": L, "group": flag, "cases": len(g),
                         "pct_eventually_returned": pct(g["offer_returned"]),
                         "pct_accepted": pct(g["outcome_activity"] == "A_Pending")})
    land = pd.DataFrame(land)

    canc = c[c["outcome_activity"] == "A_Cancelled"].copy()
    by = ev[ev[ACT] == "A_Cancelled"].groupby(CASE)[RES].last()
    canc["cancelled_by_system"] = canc.index.map(by) == SYSTEM_USER
    bins = [-0.01, 7, 14, 21, 28, 29.5, 31.5, 60, 1000]
    labels = ["0-7", "8-14", "15-21", "22-28", "28-29.5", "29.5-31.5 (30-day rule)", "31.5-60", "60+"]
    canc["band"] = pd.cut(canc["days_last_offer_to_outcome"], bins, labels=labels)
    ct = (canc.groupby(["band", "offer_returned"], observed=False).size().unstack(fill_value=0)
          .rename(columns={False: "never_returned", True: "returned"}).reset_index())
    ct["total"] = ct["never_returned"] + ct["returned"]
    ct["pct_of_cancelled"] = (100 * ct["total"] / len(canc)).round(1)

    rule = canc["band"] == "29.5-31.5 (30-day rule)"
    fu = s["n_followup_calls"]
    m = {
        "median_days_offer_to_return": round(ret.median(), 2),
        "pct_returns_within_14_days": pct(ret <= 14),
        "pct_still_returned_if_not_by_day_14": curve.loc[curve.day == 14, "pct_eventually_returned"].iat[0],
        "pct_still_returned_if_not_by_day_21": curve.loc[curve.day == 21, "pct_eventually_returned"].iat[0],
        "median_days_to_first_followup": round(s["days_to_first_followup"].median(), 2),
        "pct_cases_with_no_followup_call": pct(fu == 0),
        "pct_cases_with_exactly_one_followup": pct(fu == 1),
        "landmark7_returned_called": land.query("landmark_day==7 and group=='called by day L'")["pct_eventually_returned"].iat[0],
        "landmark7_returned_not_called": land.query("landmark_day==7 and group=='not called by day L'")["pct_eventually_returned"].iat[0],
        "cancellations_in_30_day_window": int(rule.sum()),
        "pct_cancellations_in_30_day_window": pct(rule),
        "pct_of_30_day_cancellations_by_system": pct(canc.loc[rule, "cancelled_by_system"]),
        "pct_of_30_day_cancellations_never_returned": pct(~canc.loc[rule, "offer_returned"]),
        "cancellations_within_7_days": int((canc["band"] == "0-7").sum()),
        "followup_calls_per_never_returned_case": round(s.loc[~s["offer_returned"], "n_followup_calls"].mean(), 2),
        "followup_calls_per_returned_case": round(s.loc[s["offer_returned"], "n_followup_calls"].mean(), 2),
    }
    return curve, land, ct, m


def h04(c: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    # Internal decision time: first return -> A_Pending, for accepted loans with no incomplete loop
    # (no customer wait inside, so the elapsed time is Meridian's own queue and processing time)
    a = c[(c["outcome_activity"] == "A_Pending") & (c["n_incomplete"] == 0)].copy()
    wk_of = lambda t: t.dt.tz_localize(None).dt.to_period("W").dt.start_time  # noqa: E731
    a["week"] = wk_of(a["t_first_return"])
    ret_week = c.dropna(subset=["t_first_return"]).assign(
        week=lambda d: wk_of(d["t_first_return"])).groupby("week").size()
    wk = a.groupby("week").agg(clean_accepted=("days_return_to_decision", "size"),
                               median_internal_decision_days=("days_return_to_decision", "median"))
    wk["returns_received"] = ret_week
    # Full weeks from February to November only: January is a ramp-up (returns only from cases
    # started in 2016) and December onward has a shrinking inflow before the extract date
    wk = wk[(wk.index >= "2016-02-01") & (wk.index <= "2016-11-28")].reset_index()
    corr = wk["returns_received"].corr(wk["median_internal_decision_days"], method="spearman")

    acc = c[(c["outcome_activity"] == "A_Pending")].copy()
    acc["loops"] = acc["n_incomplete"].clip(upper=2).map(lambda x: "2+" if x == 2 else str(int(x)))
    acc["staff_band"] = pd.cut(acc["n_staff"], [0, 4, 6, 8, 100], labels=["1-4", "5-6", "7-8", "9+"])
    hs = (acc.groupby(["loops", "staff_band"], observed=True)
          .agg(cases=("cycle_days", "size"), median_cycle_days=("cycle_days", "median"),
               median_handoffs=("handoffs", "median"))
          .round(2).reset_index())
    r0 = acc[acc["loops"] == "0"]
    m = {
        "spearman_weekly_returns_vs_internal_days": round(corr, 2),
        "median_internal_decision_days_clean_cases": round(a["days_return_to_decision"].median(), 2),
        "median_staff_per_case_accepted": acc["n_staff"].median(),
        "accepted_0_loops_cycle_1to4_staff": hs.query("loops=='0' and staff_band=='1-4'")["median_cycle_days"].iat[0],
        "accepted_0_loops_cycle_9plus_staff": hs.query("loops=='0' and staff_band=='9+'")["median_cycle_days"].iat[0],
        "spearman_staff_vs_cycle_0_loops": round(r0["n_staff"].corr(r0["cycle_days"], method="spearman"), 2),
    }
    return wk.round({"median_internal_decision_days": 2}), hs, m


def h05(c: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    x = c[c["closed"]].copy()
    x["offers"] = np.where(x["n_offers"] > 1, "2+ offers", "1 offer")
    t = x.groupby("offers").agg(
        cases=("cycle_days", "size"),
        pct_accepted=("outcome_activity", lambda s: pct(s == "A_Pending")),
        pct_cancelled=("outcome_activity", lambda s: pct(s == "A_Cancelled")),
        pct_returned=("offer_returned", lambda s: pct(s)),
        median_cycle_days=("cycle_days", "median")).round(2).reset_index()
    tt = t.set_index("offers")
    return t, {"pct_accepted_1_offer": tt.loc["1 offer", "pct_accepted"],
               "pct_accepted_2plus_offers": tt.loc["2+ offers", "pct_accepted"],
               "pct_cancelled_1_offer": tt.loc["1 offer", "pct_cancelled"],
               "pct_cancelled_2plus_offers": tt.loc["2+ offers", "pct_cancelled"]}


def h06(c: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    rows = []
    groups = [(o, g) for o, g in c.groupby("origin")]
    groups += [(f"{o}, New credit only", g[g["ApplicationType"] == "New credit"]) for o, g in c.groupby("origin")]
    for o, g in groups:
        cl = g[g["closed"]]
        rows.append({
            "origin": o, "cases": len(g),
            "pct_offer_returned": pct(g.loc[g["t_first_offer_sent"].notna(), "offer_returned"]),
            "pct_accepted": pct(cl["outcome_activity"] == "A_Pending"),
            "pct_cancelled": pct(cl["outcome_activity"] == "A_Cancelled"),
            "pct_denied": pct(cl["outcome_activity"] == "A_Denied"),
            "pct_first_time_complete": pct(g.loc[g["validated"], "n_incomplete"] == 0),
            "median_days_to_first_offer": round(g["days_to_first_offer"].median(), 2),
            "median_days_offer_to_return": round(g["days_offer_to_return"].median(), 2),
            "median_cycle_days": round(cl["cycle_days"].median(), 2),
            "pct_limit_raise": pct(g["ApplicationType"] == "Limit raise"),
            "median_requested_amount": g["RequestedAmount"].median(),
        })
    t = pd.DataFrame(rows)
    tt = t.set_index("origin")
    return t, {"pct_accepted_online": tt.loc["Online form", "pct_accepted"],
               "pct_accepted_staff": tt.loc["Staff-created", "pct_accepted"],
               "pct_cancelled_online": tt.loc["Online form", "pct_cancelled"],
               "pct_cancelled_staff": tt.loc["Staff-created", "pct_cancelled"],
               "median_days_offer_to_return_online": tt.loc["Online form", "median_days_offer_to_return"],
               "median_days_offer_to_return_staff": tt.loc["Staff-created", "median_days_offer_to_return"],
               "pct_accepted_online_new_credit": tt.loc["Online form, New credit only", "pct_accepted"],
               "pct_accepted_staff_new_credit": tt.loc["Staff-created, New credit only", "pct_accepted"],
               "pct_cancelled_online_new_credit": tt.loc["Online form, New credit only", "pct_cancelled"],
               "pct_cancelled_staff_new_credit": tt.loc["Staff-created, New credit only", "pct_cancelled"]}


def main() -> None:
    ev = load_events([CASE, ACT, TS, RES])
    c = pd.read_parquet(PROCESSED / "case_metrics.parquet")
    o = pd.read_parquet(PROCESSED / "offers.parquet")
    c["incomplete_days"] = incomplete_days(ev, c).reindex(c.index, fill_value=0)

    dec = decomposition(c)
    save(dec, EVIDENCE, "cycle_time_decomposition")
    t1, m1 = h01(c); save(t1, EVIDENCE, "h01_incomplete_loops")
    t2, s2, m2 = h02(c, o); save(t2, EVIDENCE, "h02_channel_offers"); save(s2, EVIDENCE, "h02_channel_strata")
    cu, la, ct, m3 = h03(c, ev)
    save(cu, EVIDENCE, "h03_return_curve"); save(la, EVIDENCE, "h03_followup_landmark"); save(ct, EVIDENCE, "h03_cancel_timing")
    wk, hs, m4 = h04(c); save(wk, EVIDENCE, "h04_weekly_load"); save(hs, EVIDENCE, "h04_handoffs")
    t5, m5 = h05(c); save(t5, EVIDENCE, "h05_offers")
    t6, m6 = h06(c); save(t6, EVIDENCE, "h06_origin")
    d0 = dec[dec["owner"] != ""]
    m1["pct_accepted_cycle_time_customer_wait"] = round(d0.loc[d0["owner"] == "Customer", "pct_of_cycle_time"].sum(), 1)
    m4["pct_accepted_cycle_time_meridian_owned"] = round(d0.loc[d0["owner"] == "Meridian", "pct_of_cycle_time"].sum(), 1)
    m2["mail_minus_online_median_days_to_return"] = round(m2["median_days_to_return_mail"] - m2["median_days_to_return_online"], 2)
    m6["accepted_gap_points_new_credit"] = round(m6["pct_accepted_staff_new_credit"] - m6["pct_accepted_online_new_credit"], 1)

    rows = []
    for hid, m in [("H-01", m1), ("H-02", m2), ("H-03", m3), ("H-04", m4), ("H-05", m5), ("H-06", m6)]:
        rows += [{"hypothesis": hid, "metric": k, "value": v} for k, v in m.items()]
    save(pd.DataFrame(rows), EVIDENCE, "hypothesis_summary")
    c[["incomplete_days"]].to_parquet(PROCESSED / "case_incomplete_days.parquet")
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
