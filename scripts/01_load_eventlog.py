"""
01_load_eventlog.py: Load the BPI Challenge 2017 event log and build the base tables.

Meridian Consumer Finance is a fictional name. The data is the real BPI Challenge 2017
event log (a Dutch financial institute's loan applications filed in 2016, events to 1 Feb 2017).
Source: 4TU.ResearchData, DOI 10.4121/uuid:5f3067df-f10b-45da-b98b-86ae4c7a310b

What it does
  1. (optional, --download) fetch the XES file from 4TU and verify the published MD5
  2. parse the XES with pm4py into a flat event table
  3. write:
       data/processed/eventlog.parquet     one row per event (all attributes)
       data/processed/cases.parquet/.csv   one row per application (case attributes + outcome)
       data/processed/offers.parquet/.csv  one row per offer (offer attributes + final offer status)
       data/processed/profile/*.csv        data profile used to verify every name and count
                                           written into the BA documents

Usage
  .venv/bin/python scripts/01_load_eventlog.py            # parse an existing file in data/raw/
  .venv/bin/python scripts/01_load_eventlog.py --download # fetch it first
"""

from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "BPI Challenge 2017.xes.gz"
OUT = ROOT / "data" / "processed"
PROFILE = OUT / "profile"

SOURCE_URL = (
    "https://data.4tu.nl/file/34c3f44b-3101-4ea9-8281-e38905c68b8d/"
    "f3aec4f7-d52c-4217-82f4-57d719a8298c"
)
SOURCE_MD5 = "10b37a2f78e870d78406198403ff13d2"  # published by 4TU for this file

# Application end states. A case's outcome is the last of these it reaches.
APP_END_STATES = {
    "A_Pending": "Pending (accepted, awaiting payout)",
    "A_Denied": "Denied by institute",
    "A_Cancelled": "Cancelled",
}


# --------------------------------------------------------------------------- helpers
def md5sum(path: Path) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download() -> None:
    RAW.parent.mkdir(parents=True, exist_ok=True)
    print(f"Downloading {SOURCE_URL}\n  -> {RAW}")
    urllib.request.urlretrieve(SOURCE_URL, RAW)


def verify() -> None:
    if not RAW.exists():
        sys.exit(f"Missing {RAW}. Run with --download, or place the file there manually.")
    got = md5sum(RAW)
    if got != SOURCE_MD5:
        sys.exit(f"MD5 mismatch: expected {SOURCE_MD5}, got {got}. Re-download the file.")
    print(f"MD5 verified ({got})")


def load_events() -> pd.DataFrame:
    import pm4py  # imported here so --help works without pm4py

    print("Parsing XES with pm4py (takes a few minutes)...")
    try:
        df = pm4py.read_xes(str(RAW), show_progress_bar=False)
    except TypeError:  # older pm4py without the argument
        df = pm4py.read_xes(str(RAW))
    df = pd.DataFrame(df)
    df["time:timestamp"] = pd.to_datetime(df["time:timestamp"], utc=True)
    # Some activity names carry stray whitespace in the source (e.g. "W_Shortened completion ").
    # Keep the original for traceability, and add a trimmed name used in all analysis.
    df["activity_raw"] = df["concept:name"]
    df["concept:name"] = df["concept:name"].str.strip()
    df = df.sort_values(["case:concept:name", "time:timestamp"], kind="stable").reset_index(drop=True)
    df["event_seq"] = df.groupby("case:concept:name").cumcount() + 1
    df["activity_type"] = df["concept:name"].str[:2].map(
        {"A_": "Application state", "O_": "Offer state", "W_": "Workflow item"}
    )
    return df


def build_cases(ev: pd.DataFrame) -> pd.DataFrame:
    g = ev.groupby("case:concept:name")
    case_cols = [c for c in ev.columns if c.startswith("case:") and c != "case:concept:name"]
    cases = g[case_cols].first()
    cases.columns = [c.replace("case:", "") for c in case_cols]
    cases["case_start"] = g["time:timestamp"].min()
    cases["case_end"] = g["time:timestamp"].max()
    cases["case_duration_days"] = (cases["case_end"] - cases["case_start"]).dt.total_seconds() / 86400
    cases["n_events"] = g.size()
    cases["n_resources"] = g["org:resource"].nunique()

    # Outcome = last application end state reached (A_Pending / A_Denied / A_Cancelled).
    end_ev = ev[ev["concept:name"].isin(APP_END_STATES)]
    last_end = end_ev.groupby("case:concept:name").tail(1).set_index("case:concept:name")
    cases["outcome_activity"] = last_end["concept:name"]
    cases["outcome_time"] = last_end["time:timestamp"]
    cases["outcome"] = cases["outcome_activity"].map(APP_END_STATES).fillna("No end state (open at extract)")

    # Number of distinct offers per application
    if "OfferID" in ev.columns:
        cases["n_offers"] = ev.dropna(subset=["OfferID"]).groupby("case:concept:name")["OfferID"].nunique()
        cases["n_offers"] = cases["n_offers"].fillna(0).astype(int)

    cases.index.name = "case_id"
    return cases.reset_index()


def build_offers(ev: pd.DataFrame) -> pd.DataFrame:
    """One row per offer. Offer attributes sit on the O_Create Offer event; the offer's ID is
    the EventID of that event, and later O_ events reference it in OfferID."""
    create = ev[ev["concept:name"] == "O_Create Offer"].copy()
    offer_attr = [
        c for c in ["OfferedAmount", "FirstWithdrawalAmount", "NumberOfTerms", "MonthlyCost",
                    "CreditScore", "Accepted", "Selected"] if c in create.columns
    ]
    offers = create[["case:concept:name", "EventID", "time:timestamp", "org:resource"] + offer_attr].rename(
        columns={"case:concept:name": "case_id", "EventID": "offer_id",
                 "time:timestamp": "offer_created", "org:resource": "created_by"}
    )

    # Status history per offer from O_ events that carry OfferID
    if "OfferID" in ev.columns:
        o = ev[ev["concept:name"].str.startswith("O_") & ev["OfferID"].notna()]
        last = o.groupby("OfferID").tail(1).set_index("OfferID")
        offers["final_offer_status"] = offers["offer_id"].map(last["concept:name"])
        sent = o[o["concept:name"].str.startswith("O_Sent")].groupby("OfferID").head(1).set_index("OfferID")
        offers["sent_channel"] = offers["offer_id"].map(sent["concept:name"])
        offers["offer_sent"] = offers["offer_id"].map(sent["time:timestamp"])
        ret = o[o["concept:name"] == "O_Returned"].groupby("OfferID").head(1).set_index("OfferID")
        offers["offer_returned"] = offers["offer_id"].map(ret["time:timestamp"])
    offers["offer_seq_in_case"] = offers.groupby("case_id").cumcount() + 1
    return offers.reset_index(drop=True)


def write_profile(ev: pd.DataFrame, cases: pd.DataFrame, offers: pd.DataFrame) -> None:
    PROFILE.mkdir(parents=True, exist_ok=True)

    summary = [
        ("events", len(ev)),
        ("cases", ev["case:concept:name"].nunique()),
        ("distinct_activities", ev["concept:name"].nunique()),
        ("distinct_resources", ev["org:resource"].nunique()),
        ("offers", len(offers)),
        ("first_event", ev["time:timestamp"].min().isoformat()),
        ("last_event", ev["time:timestamp"].max().isoformat()),
        ("first_case_start", cases["case_start"].min().isoformat()),
        ("last_case_start", cases["case_start"].max().isoformat()),
        ("events_per_case_mean", round(cases["n_events"].mean(), 2)),
        ("events_per_case_median", cases["n_events"].median()),
        ("source_md5", SOURCE_MD5),
    ]
    pd.DataFrame(summary, columns=["metric", "value"]).to_csv(PROFILE / "dataset_summary.csv", index=False)

    act = (ev.groupby(["activity_type", "concept:name", "activity_raw"]).agg(
        events=("concept:name", "size"), cases=("case:concept:name", "nunique"))
        .reset_index().sort_values(["activity_type", "events"], ascending=[True, False]))
    act["has_trailing_space_in_source"] = act["activity_raw"] != act["concept:name"]
    act.drop(columns="activity_raw").to_csv(PROFILE / "activity_counts.csv", index=False)

    pd.crosstab(ev["concept:name"], ev["lifecycle:transition"]).to_csv(PROFILE / "lifecycle_by_activity.csv")

    if "EventOrigin" in ev.columns:
        pd.crosstab(ev["concept:name"], ev["EventOrigin"]).to_csv(PROFILE / "origin_by_activity.csv")

    attrs = []
    for c in ev.columns:
        s = ev[c]
        nn = s.dropna()
        attrs.append({
            "attribute": c,
            "level": "case" if c.startswith("case:") else "event",
            "dtype": str(s.dtype),
            "non_null": int(s.notna().sum()),
            "pct_non_null": round(100 * s.notna().mean(), 2),
            "n_unique": int(nn.nunique()),
            "example": str(nn.iloc[0]) if len(nn) else "",
        })
    pd.DataFrame(attrs).to_csv(PROFILE / "attributes.csv", index=False)

    for col in ["case:ApplicationType", "case:LoanGoal"]:
        if col in ev.columns:
            (cases[col.replace("case:", "")].value_counts().rename_axis(col.replace("case:", ""))
             .reset_index(name="cases").to_csv(PROFILE / f"cases_by_{col.replace('case:', '')}.csv", index=False))

    cases["outcome"].value_counts().rename_axis("outcome").reset_index(name="cases").to_csv(
        PROFILE / "cases_by_outcome.csv", index=False)

    (cases.assign(month=cases["case_start"].dt.strftime("%Y-%m")).groupby("month").size()
     .rename("cases_started").reset_index().to_csv(PROFILE / "cases_by_start_month.csv", index=False))

    num = [c for c in ["RequestedAmount", "case_duration_days", "n_events", "n_offers"] if c in cases.columns]
    cases[num].describe(percentiles=[.25, .5, .75, .9]).T.round(2).to_csv(PROFILE / "case_numeric_summary.csv")
    onum = [c for c in ["OfferedAmount", "FirstWithdrawalAmount", "NumberOfTerms", "MonthlyCost", "CreditScore"]
            if c in offers.columns]
    offers[onum].describe(percentiles=[.25, .5, .75, .9]).T.round(2).to_csv(PROFILE / "offer_numeric_summary.csv")
    for c in ["final_offer_status", "sent_channel", "Accepted", "Selected"]:
        if c in offers.columns:
            offers[c].value_counts(dropna=False).rename_axis(c).reset_index(name="offers").to_csv(
                PROFILE / f"offers_by_{c}.csv", index=False)


def write_headlines(ev: pd.DataFrame, cases: pd.DataFrame) -> None:
    """Initial data scan for Phase 1 (Discovery). These are preliminary figures that the
    charter cites; the formal KPI baseline is produced in 03_kpi_baseline.py."""
    n = len(cases)
    reached = lambda act: set(ev.loc[ev["concept:name"] == act, "case:concept:name"])  # noqa: E731
    sub, ret, inc, val = (reached(a) for a in ["A_Submitted", "O_Returned", "A_Incomplete", "A_Validating"])
    c = cases.assign(online=cases["case_id"].isin(sub), returned=cases["case_id"].isin(ret),
                     incomplete=cases["case_id"].isin(inc), validated=cases["case_id"].isin(val))
    canc = c[c["outcome_activity"] == "A_Cancelled"]
    system_user = "User_1"  # creates every A_Submitted event, i.e. the online system account

    rows = [
        ("cases_total", n, "cases", "All applications in the log"),
        ("cases_submitted_online", int(c["online"].sum()), "cases", "Reached A_Submitted (online form)"),
        ("pct_submitted_online", round(100 * c["online"].mean(), 1), "%", ""),
        ("cases_created_by_staff", int((~c["online"]).sum()), "cases", "No A_Submitted; created by a staff user"),
        ("cases_offer_returned", int(c["returned"].sum()), "cases", "Customer returned at least one offer (O_Returned)"),
        ("pct_offer_returned", round(100 * c["returned"].mean(), 1), "%", ""),
        ("cases_validated", int(c["validated"].sum()), "cases", "Reached A_Validating"),
        ("cases_with_incomplete", int(c["incomplete"].sum()), "cases", "At least one A_Incomplete"),
        ("pct_incomplete_of_all", round(100 * c["incomplete"].mean(), 1), "%", ""),
        ("pct_incomplete_of_validated", round(100 * c["incomplete"].sum() / c["validated"].sum(), 1), "%",
         "Share of validated cases that hit at least one incomplete-file loop"),
        ("pct_validated_first_time_complete",
         round(100 * (c["validated"] & ~c["incomplete"]).sum() / c["validated"].sum(), 1), "%",
         "Validated cases with no A_Incomplete"),
        ("cases_multi_offer", int((c["n_offers"] > 1).sum()), "cases", "More than one offer"),
        ("pct_multi_offer", round(100 * (c["n_offers"] > 1).mean(), 1), "%", ""),
        ("cancelled_without_return", int((~canc["returned"]).sum()), "cases",
         "Cancelled and the customer never returned an offer"),
        ("pct_cancelled_without_return", round(100 * (~canc["returned"]).mean(), 1), "%", "Of cancelled cases"),
        ("system_user_event_share_pct", round(100 * (ev["org:resource"] == system_user).mean(), 1), "%",
         f"{system_user} = online system account"),
        ("human_resources", ev.loc[ev["org:resource"] != system_user, "org:resource"].nunique(), "users",
         "Distinct staff user IDs (excludes system account)"),
    ]
    for oc, grp in c.groupby("outcome"):
        rows.append((f"outcome_cases::{oc}", len(grp), "cases", ""))
        rows.append((f"outcome_pct::{oc}", round(100 * len(grp) / n, 1), "%", ""))
        rows.append((f"median_case_days::{oc}", round(grp["case_duration_days"].median(), 1), "days",
                     "First to last event in case"))
    rows.append(("median_case_days::all", round(c["case_duration_days"].median(), 1), "days",
                 "First to last event in case"))
    pd.DataFrame(rows, columns=["metric", "value", "unit", "definition"]).to_csv(
        PROFILE / "discovery_headlines.csv", index=False)


# --------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--download", action="store_true", help="download the XES from 4TU first")
    args = ap.parse_args()

    if args.download and not RAW.exists():
        download()
    verify()

    OUT.mkdir(parents=True, exist_ok=True)
    ev = load_events()
    cases = build_cases(ev)
    offers = build_offers(ev)

    ev.to_parquet(OUT / "eventlog.parquet", index=False)
    for name, df in [("cases", cases), ("offers", offers)]:
        df.to_parquet(OUT / f"{name}.parquet", index=False)
        df.to_csv(OUT / f"{name}.csv", index=False)
    write_profile(ev, cases, offers)
    write_headlines(ev, cases)

    print(f"events={len(ev):,} cases={len(cases):,} offers={len(offers):,}")
    print(f"Wrote tables to {OUT.relative_to(ROOT)} and profile to {PROFILE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
