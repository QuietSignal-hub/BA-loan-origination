"""
02_process_mining.py: As-is process mining on the BPI Challenge 2017 log (Meridian Consumer Finance, fictional name).

Builds
  data/processed/work_sessions.parquet   one row per staff work session on a W_ item (start/resume -> suspend/complete/abort)
  data/processed/case_metrics.parquet/.csv   one row per application with milestones, timings, rework, touches, handoffs
  data/processed/mining/*.csv            process map edges, variants, rework, step times, funnel, drop-off,
                                         work by item, handoffs, role overlap
Run after 01_load_eventlog.py.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from lo_common import (ACT, CASE, LANE, LC, MINING, PROCESSED, RES, SESSION_CAP_MIN, SYSTEM_USER, TS,
                       days, describe_days, load_events, save)


# --------------------------------------------------------------------------- work sessions
def work_sessions(ev: pd.DataFrame) -> pd.DataFrame:
    """Active work on a W_ item runs from start/resume to the next suspend/complete/ate_abort of the same
    work item in the same case. schedule and withdraw are not work. Sessions are capped at SESSION_CAP_MIN."""
    w = ev[ev[ACT].str.startswith("W_")][[CASE, ACT, LC, RES, TS]].sort_values([CASE, ACT, TS], kind="stable")
    rows = []
    for (cid, act), g in w.groupby([CASE, ACT], sort=False):
        open_ = None
        for t, lc, r in zip(g[TS], g[LC], g[RES]):
            if lc in ("start", "resume"):
                open_ = (t, r, lc)
            elif lc in ("suspend", "complete", "ate_abort") and open_ is not None:
                rows.append((cid, act, open_[1], open_[2], open_[0], t, lc))
                open_ = None
    s = pd.DataFrame(rows, columns=["case_id", "work_item", "resource", "opened_by", "t_start", "t_end", "closed_by"])
    s["minutes_raw"] = (s["t_end"] - s["t_start"]).dt.total_seconds() / 60
    s["minutes"] = s["minutes_raw"].clip(upper=SESSION_CAP_MIN)
    s["lane"] = s["work_item"].map(LANE)
    s["is_staff"] = s["resource"] != SYSTEM_USER
    return s


# --------------------------------------------------------------------------- case metrics
def first_time(ev, act, how="min"):
    return getattr(ev[ev[ACT] == act].groupby(CASE)[TS], how)()


def case_metrics(ev: pd.DataFrame, cases: pd.DataFrame, offers: pd.DataFrame, ws: pd.DataFrame) -> pd.DataFrame:
    c = cases.set_index("case_id").copy()
    sent = ev[ev[ACT].str.startswith("O_Sent")]
    c["t_first_offer_sent"] = sent.groupby(CASE)[TS].min()
    c["t_last_offer_sent"] = sent.groupby(CASE)[TS].max()
    c["t_first_return"] = first_time(ev, "O_Returned")
    c["t_first_validation"] = first_time(ev, "A_Validating")
    c["t_accepted_for_processing"] = first_time(ev, "A_Accepted")

    c["online_submitted"] = c.index.isin(ev.loc[ev[ACT] == "A_Submitted", CASE])
    c["origin"] = np.where(c["online_submitted"], "Online form", "Staff-created")
    c["closed"] = c["outcome_activity"].notna()

    c["cycle_days"] = days(c["case_start"], c["outcome_time"])
    c["days_to_first_offer"] = days(c["case_start"], c["t_first_offer_sent"])
    c["days_offer_to_return"] = days(c["t_first_offer_sent"], c["t_first_return"])
    c["days_return_to_decision"] = days(c["t_first_return"], c["outcome_time"])
    c["days_last_offer_to_outcome"] = days(c["t_last_offer_sent"], c["outcome_time"])

    cnt = ev.groupby([CASE, ACT]).size().unstack(fill_value=0)
    c["n_incomplete"] = cnt.get("A_Incomplete", 0)
    c["n_validating"] = cnt.get("A_Validating", 0)
    c["offer_returned"] = c["t_first_return"].notna()
    c["validated"] = c["t_first_validation"].notna()

    # Channel of the first offer that was sent
    o = offers.dropna(subset=["offer_sent"]).sort_values("offer_sent")
    c["first_offer_channel"] = o.groupby("case_id")["sent_channel"].first().str.replace(
        r"O_Sent \((.*)\)", r"\1", regex=True)
    c["any_online_only_offer"] = c.index.isin(o.loc[o["sent_channel"] == "O_Sent (online only)", "case_id"])

    # Follow-up calls after the offer: W_Call after offers sessions starting > 1 hour after the first send
    # (the first session is opened at the moment of sending, see 05_as_is_analysis.md)
    call = ws[(ws["work_item"] == "W_Call after offers") & ws["is_staff"]].join(c["t_first_offer_sent"], on="case_id")
    call["d"] = days(call["t_first_offer_sent"], call["t_start"])
    fu = call[call["d"] > 1 / 24]
    c["n_followup_calls"] = fu.groupby("case_id").size().reindex(c.index, fill_value=0)
    c["days_to_first_followup"] = fu.groupby("case_id")["d"].min()

    # Touches, work time, staff and handoffs (staff only, system account excluded)
    st = ws[ws["is_staff"]]
    c["touches"] = st.groupby("case_id").size().reindex(c.index, fill_value=0)
    c["work_minutes"] = st.groupby("case_id")["minutes"].sum().reindex(c.index, fill_value=0)
    c["work_wait_ratio_pct"] = 100 * (c["work_minutes"] / 1440) / c["cycle_days"].where(c["cycle_days"] > 0)
    h = ev[ev[RES] != SYSTEM_USER].sort_values([CASE, TS])
    chg = (h.groupby(CASE)[RES].shift() != h[RES]) & h.groupby(CASE)[RES].shift().notna()
    c["handoffs"] = chg.groupby(h[CASE]).sum().reindex(c.index, fill_value=0)
    c["n_staff"] = h.groupby(CASE)[RES].nunique().reindex(c.index, fill_value=0)

    # Stage at which a cancelled application was lost
    last_a = (ev[ev[ACT].str.startswith("A_") & ~ev[ACT].isin(["A_Cancelled"])]
              .groupby(CASE)[ACT].last())
    stage = np.select(
        [c["t_first_offer_sent"].isna(), ~c["offer_returned"], last_a.reindex(c.index) == "A_Incomplete"],
        ["Before offer sent", "Offer sent, never returned", "Waiting for missing documents"],
        default="In validation after return")
    c["loss_stage"] = np.where(c["outcome_activity"] == "A_Cancelled", stage, "")
    c.index.name = "case_id"
    return c


# --------------------------------------------------------------------------- mining outputs
def process_map(ev: pd.DataFrame) -> None:
    import pm4py

    ao = ev[ev[ACT].str[:2].isin(["A_", "O_"])][[CASE, ACT, TS]]
    dfg, start, end = pm4py.discover_dfg(ao, activity_key=ACT, case_id_key=CASE, timestamp_key=TS)
    perf, _, _ = pm4py.discover_performance_dfg(ao, activity_key=ACT, case_id_key=CASE, timestamp_key=TS)
    rows = [{"source": a, "target": b, "frequency": f,
             "median_hours": round(perf[(a, b)]["median"] / 3600, 2),
             "mean_hours": round(perf[(a, b)]["mean"] / 3600, 2)} for (a, b), f in dfg.items()]
    rows += [{"source": "START", "target": a, "frequency": f} for a, f in start.items()]
    rows += [{"source": a, "target": "END", "frequency": f} for a, f in end.items()]
    save(pd.DataFrame(rows).sort_values("frequency", ascending=False), MINING, "dfg_edges")


def variants(ev: pd.DataFrame, cm: pd.DataFrame) -> None:
    """Variants on application and offer states (W_ items make nearly every case unique)."""
    ao = ev[ev[ACT].str[:2].isin(["A_", "O_"])]
    seq = ao.groupby(CASE)[ACT].agg(" > ".join).rename("variant")
    df = cm[["closed", "outcome_activity", "cycle_days", "n_incomplete", "n_offers"]].join(seq)
    g = df.groupby("variant")
    v = pd.DataFrame({
        "cases": g.size(),
        "median_cycle_days": g["cycle_days"].median().round(2),
        "p90_cycle_days": g["cycle_days"].quantile(.9).round(2),
        "outcome": g["outcome_activity"].agg(lambda s: s.mode().iat[0] if s.notna().any() else "Open"),
        "incomplete_loops": g["n_incomplete"].max(),
        "offers": g["n_offers"].max(),
        "steps": g["variant"].first().str.count(" > ") + 1,
    }).sort_values("cases", ascending=False).reset_index()
    v.insert(0, "rank", np.arange(1, len(v) + 1))
    v["pct_cases"] = (100 * v["cases"] / len(df)).round(2)
    v["cum_pct"] = v["pct_cases"].cumsum().round(2)
    v["submitted_online"] = v["variant"].str.contains("A_Submitted")
    v["channel"] = np.where(v["variant"].str.contains(r"online only\)"), "online only", "mail and online")
    save(v.head(25), MINING, "variants_top25")
    save(pd.DataFrame([
        ("distinct_variants", len(v)),
        ("cases", len(df)),
        ("top1_pct", v["pct_cases"].iat[0]),
        ("top5_cum_pct", v["cum_pct"].iat[4]),
        ("top10_cum_pct", v["cum_pct"].iat[9]),
        ("variants_with_one_case", int((v["cases"] == 1).sum())),
        ("pct_cases_in_singleton_variants", round(100 * (v["cases"] == 1).sum() / len(df), 2)),
    ], columns=["metric", "value"]), MINING, "variant_summary")


def rework(ev: pd.DataFrame, cm: pd.DataFrame, ws: pd.DataFrame) -> None:
    rows = []
    cnt = ev.groupby([CASE, ACT]).size().unstack(fill_value=0)
    for act in ["A_Incomplete", "A_Validating", "O_Create Offer", "O_Sent (mail and online)"]:
        s = cnt[act]
        rows.append({"item": act, "measure": "events per case", "cases_with_item": int((s > 0).sum()),
                     "cases_repeated": int((s > 1).sum()), "pct_of_all_cases_repeated": round(100 * (s > 1).mean(), 1),
                     "max_per_case": int(s.max()), "mean_when_present": round(s[s > 0].mean(), 2)})
    sc = ws[ws["is_staff"]].groupby(["case_id", "work_item"]).size().unstack(fill_value=0)
    for wi in ["W_Validate application", "W_Call incomplete files", "W_Complete application", "W_Call after offers"]:
        s = sc[wi]
        rows.append({"item": wi, "measure": "staff work sessions per case", "cases_with_item": int((s > 0).sum()),
                     "cases_repeated": int((s > 1).sum()), "pct_of_all_cases_repeated": round(100 * (s > 1).mean(), 1),
                     "max_per_case": int(s.max()), "mean_when_present": round(s[s > 0].mean(), 2)})
    save(pd.DataFrame(rows), MINING, "rework")

    v = cm[cm["validated"]]
    dist = v["n_incomplete"].clip(upper=4).value_counts().sort_index()
    save(pd.DataFrame({"incomplete_loops": dist.index.map(lambda x: "4+" if x == 4 else str(x)),
                       "cases": dist.values, "pct_of_validated": (100 * dist.values / len(v)).round(1)}),
         MINING, "incomplete_loop_distribution")


def step_times(ev: pd.DataFrame, cm: pd.DataFrame) -> None:
    c = cm
    seg = {
        "1 Created -> accepted for processing (A_Accepted)": days(c["case_start"], c["t_accepted_for_processing"]),
        "2 Created -> first offer sent": c["days_to_first_offer"],
        "3 First offer sent -> first offer returned": c["days_offer_to_return"],
        "4 First return -> decision (accepted loans)": c.loc[c["outcome_activity"] == "A_Pending", "days_return_to_decision"],
        "5 Created -> decision, all closed cases": c["cycle_days"],
        "5a Created -> A_Pending": c.loc[c["outcome_activity"] == "A_Pending", "cycle_days"],
        "5b Created -> A_Denied": c.loc[c["outcome_activity"] == "A_Denied", "cycle_days"],
        "5c Created -> A_Cancelled": c.loc[c["outcome_activity"] == "A_Cancelled", "cycle_days"],
        "6 Last offer sent -> A_Cancelled": c.loc[c["outcome_activity"] == "A_Cancelled", "days_last_offer_to_outcome"],
    }
    # Inside the incomplete loop: A_Incomplete -> next A_Validating (customer sends missing documents)
    a = ev[ev[ACT].isin(["A_Incomplete", "A_Validating"])].sort_values([CASE, TS])
    nxt = a.groupby(CASE)[ACT].shift(-1)
    tn = a.groupby(CASE)[TS].shift(-1)
    m = (a[ACT] == "A_Incomplete") & (nxt == "A_Validating")
    seg["7 A_Incomplete -> next A_Validating (documents back)"] = days(a.loc[m, TS], tn[m])
    rows = [{"segment": k, **describe_days(v)} for k, v in seg.items()]
    save(pd.DataFrame(rows), MINING, "step_times_days")


def funnel(cm: pd.DataFrame) -> None:
    n = len(cm)
    stages = [
        ("1 Application created", n),
        ("2 Offer created", int((cm["n_offers"] > 0).sum())),
        ("3 Offer sent to customer", int(cm["t_first_offer_sent"].notna().sum())),
        ("4 Offer returned by customer", int(cm["offer_returned"].sum())),
        ("5 Accepted loan (A_Pending)", int((cm["outcome_activity"] == "A_Pending").sum())),
    ]
    f = pd.DataFrame(stages, columns=["stage", "cases"])
    f["pct_of_created"] = (100 * f["cases"] / n).round(1)
    f["pct_of_previous"] = (100 * f["cases"] / f["cases"].shift(1).fillna(n)).round(1)
    f["lost_from_previous"] = (f["cases"].shift(1).fillna(n) - f["cases"]).astype(int)
    f["pct_lost_from_previous"] = (100 - f["pct_of_previous"]).round(1)
    save(f, MINING, "funnel")

    out = cm["outcome"].value_counts().rename_axis("outcome").reset_index(name="cases")
    out["pct"] = (100 * out["cases"] / n).round(1)
    save(out, MINING, "outcomes")

    canc = cm[cm["outcome_activity"] == "A_Cancelled"]
    d = canc["loss_stage"].value_counts().rename_axis("loss_stage").reset_index(name="cases")
    d["pct_of_cancelled"] = (100 * d["cases"] / len(canc)).round(1)
    d["pct_of_all_cases"] = (100 * d["cases"] / n).round(1)
    save(d, MINING, "dropoff_cancelled_by_stage")

    den = cm[cm["outcome_activity"] == "A_Denied"]
    save(pd.DataFrame([
        ("denied_cases", len(den)),
        ("denied_after_return_pct", round(100 * den["offer_returned"].mean(), 1)),
        ("denied_with_incomplete_loop_pct", round(100 * (den["n_incomplete"] > 0).mean(), 1)),
        ("denied_median_cycle_days", round(den["cycle_days"].median(), 2)),
    ], columns=["metric", "value"]), MINING, "denied_profile")


def work_and_handoffs(ev: pd.DataFrame, cm: pd.DataFrame, ws: pd.DataFrame) -> None:
    st = ws[ws["is_staff"]]
    g = st.groupby("work_item")
    w = pd.DataFrame({
        "lane": g["lane"].first(),
        "sessions": g.size(),
        "cases": g["case_id"].nunique(),
        "staff_users": g["resource"].nunique(),
        "median_session_min": g["minutes"].median().round(2),
        "p90_session_min": g["minutes"].quantile(.9).round(2),
        "total_work_hours": (g["minutes"].sum() / 60).round(0),
    })
    w["sessions_per_case"] = (w["sessions"] / w["cases"]).round(2)
    w["work_min_per_case"] = (60 * w["total_work_hours"] / w["cases"]).round(1)
    w["pct_of_total_work"] = (100 * w["total_work_hours"] / w["total_work_hours"].sum()).round(1)
    save(w.sort_values("total_work_hours", ascending=False).reset_index(), MINING, "work_by_item")

    save(pd.DataFrame([
        ("staff_sessions", len(st)),
        ("sessions_over_cap_pct", round(100 * (ws["minutes_raw"] > SESSION_CAP_MIN).mean(), 3)),
        ("max_session_minutes_raw", round(ws["minutes_raw"].max(), 1)),
        ("total_staff_work_hours", round(st["minutes"].sum() / 60, 0)),
    ], columns=["metric", "value"]), MINING, "work_session_summary")

    # Handoffs: consecutive staff work sessions in a case by different users, by lane pair
    s = st.sort_values(["case_id", "t_start"])
    prev_res = s.groupby("case_id")["resource"].shift()
    prev_lane = s.groupby("case_id")["lane"].shift()
    hand = s[prev_res.notna() & (prev_res != s["resource"])].assign(from_lane=prev_lane, to_lane=s["lane"])
    mat = pd.crosstab(hand["from_lane"], hand["to_lane"])
    save(mat, MINING, "handoff_matrix_lanes", index=True)

    closed = cm[cm["closed"]]
    save(pd.DataFrame([
        ("median_staff_per_case", closed["n_staff"].median()),
        ("mean_staff_per_case", round(closed["n_staff"].mean(), 2)),
        ("median_handoffs_per_case", closed["handoffs"].median()),
        ("mean_handoffs_per_case", round(closed["handoffs"].mean(), 2)),
        ("p90_handoffs_per_case", closed["handoffs"].quantile(.9)),
        ("work_session_handoffs_total", len(hand)),
        ("work_session_handoffs_per_case", round(len(hand) / closed.shape[0], 2)),
    ], columns=["metric", "value"]), MINING, "handoff_summary")

    # Role overlap: do the same staff do Loan Officer and Validator work? (tests assumption A-09)
    lanes = st.groupby("resource")["lane"].agg(lambda x: set(x))
    lo, va = lanes.apply(lambda s: "Loan Officer" in s), lanes.apply(lambda s: "Validator" in s)
    fr = lanes.apply(lambda s: "Fraud" in s)
    save(pd.DataFrame([
        ("staff_users_with_work_sessions", len(lanes)),
        ("do_loan_officer_work", int(lo.sum())),
        ("do_validator_work", int(va.sum())),
        ("do_both_lo_and_validator", int((lo & va).sum())),
        ("pct_do_both", round(100 * (lo & va).mean(), 1)),
        ("do_fraud_work", int(fr.sum())),
    ], columns=["metric", "value"]), MINING, "role_overlap")
    # Share of each user's work time by lane -> classify primary lane
    share = st.pivot_table(index="resource", columns="lane", values="minutes", aggfunc="sum", fill_value=0)
    share = share.div(share.sum(axis=1), axis=0)
    prim = share.idxmax(axis=1).value_counts().rename_axis("primary_lane").reset_index(name="staff_users")
    prim["users_with_70pct_plus_in_lane"] = prim["primary_lane"].map(lambda l: int((share[l] >= .7).sum()))
    save(prim, MINING, "staff_primary_lane")


def main() -> None:
    ev = load_events()
    cases = pd.read_parquet(PROCESSED / "cases.parquet")
    offers = pd.read_parquet(PROCESSED / "offers.parquet")

    print("building work sessions...")
    ws = work_sessions(ev)
    ws.to_parquet(PROCESSED / "work_sessions.parquet", index=False)

    print("building case metrics...")
    cm = case_metrics(ev, cases, offers, ws)
    cm.to_parquet(PROCESSED / "case_metrics.parquet")
    cm.to_csv(PROCESSED / "case_metrics.csv")

    print("mining outputs...")
    process_map(ev)
    variants(ev, cm)
    rework(ev, cm, ws)
    step_times(ev, cm)
    funnel(cm)
    work_and_handoffs(ev, cm, ws)
    print(f"done: {len(ws):,} work sessions, {len(cm):,} cases -> {MINING.relative_to(PROCESSED.parent.parent)}")


if __name__ == "__main__":
    main()
