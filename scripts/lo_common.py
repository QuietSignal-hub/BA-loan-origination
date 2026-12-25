"""Shared paths, constants and small helpers for the analysis scripts."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
PROFILE = PROCESSED / "profile"
MINING = PROCESSED / "mining"
KPI = PROCESSED / "kpi"
EVIDENCE = PROCESSED / "evidence"
CHARTS = ROOT / "docs" / "img"

SYSTEM_USER = "User_1"          # online system account (assumption A-03)
SESSION_CAP_MIN = 8 * 60        # cap a single work session at 8 hours (assumption A-11)
END_STATES = ["A_Pending", "A_Denied", "A_Cancelled"]
SEED = 2017

CASE = "case:concept:name"
ACT = "concept:name"
TS = "time:timestamp"
LC = "lifecycle:transition"
RES = "org:resource"

# Functional lane for each work item (assumption A-09). Staff are largely generalists, so these are
# lanes of work, not separate teams; 02_process_mining.py measures the overlap.
LANE = {
    "W_Handle leads": "Loan Officer",
    "W_Complete application": "Loan Officer",
    "W_Shortened completion": "Loan Officer",
    "W_Call after offers": "Loan Officer",
    "W_Validate application": "Validator",
    "W_Call incomplete files": "Validator",
    "W_Assess potential fraud": "Fraud",
    "W_Personal Loan collection": "Out of scope",
}


def load_events(cols: list[str] | None = None) -> pd.DataFrame:
    return pd.read_parquet(PROCESSED / "eventlog.parquet", columns=cols)


def days(a: pd.Series, b: pd.Series) -> pd.Series:
    """b - a in days."""
    return (b - a).dt.total_seconds() / 86400


def save(df: pd.DataFrame, folder: Path, name: str, index: bool = False) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    df.to_csv(folder / f"{name}.csv", index=index)


def describe_days(s: pd.Series) -> dict:
    s = s.dropna()
    return {"n": int(len(s)), "mean": round(s.mean(), 2), "median": round(s.median(), 2),
            "p25": round(s.quantile(.25), 2), "p75": round(s.quantile(.75), 2), "p90": round(s.quantile(.9), 2)}
