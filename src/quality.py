# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date
from typing import List, Tuple

import pandas as pd

from .schema import required_columns


def run_quality_checks(df: pd.DataFrame, as_of: date | None = None) -> Tuple[pd.DataFrame, pd.DataFrame]:
    if as_of is None:
        as_of = date.today()

    issues: List[dict] = []

    n_rows = len(df)
    missing_cols = [c for c in required_columns() if c not in df.columns]
    for c in missing_cols:
        issues.append({"issue_type": f"Missing required column: {c}", "severity": "Critical", "count": n_rows, "examples": "—"})

    # numeric checks
    for col in ["required_headcount", "scheduled_headcount", "present_headcount", "qualified_present", "training_in_progress", "incidents_near_miss"]:
        if col in df.columns:
            vals = pd.to_numeric(df[col], errors="coerce")
            neg = vals < 0
            if int(neg.sum()) > 0:
                issues.append({"issue_type": f"Negative values in {col}", "severity": "High", "count": int(neg.sum()), "examples": "—"})

    if "present_headcount" in df.columns and "scheduled_headcount" in df.columns:
        pres = pd.to_numeric(df["present_headcount"], errors="coerce")
        sch = pd.to_numeric(df["scheduled_headcount"], errors="coerce")
        bad = pres > sch
        if int(bad.sum()) > 0:
            issues.append({"issue_type": "present_headcount > scheduled_headcount", "severity": "Medium", "count": int(bad.sum()), "examples": "—"})

    if "qualified_present" in df.columns and "present_headcount" in df.columns:
        q = pd.to_numeric(df["qualified_present"], errors="coerce")
        pres = pd.to_numeric(df["present_headcount"], errors="coerce")
        bad = q > pres
        if int(bad.sum()) > 0:
            issues.append({"issue_type": "qualified_present > present_headcount", "severity": "High", "count": int(bad.sum()), "examples": "—"})

    # date parsing
    if "date" in df.columns:
        parsed = pd.to_datetime(df["date"], errors="coerce")
        bad = parsed.isna()
        if int(bad.sum()) > 0:
            issues.append({"issue_type": "Invalid date format", "severity": "Medium", "count": int(bad.sum()), "examples": "—"})

    summary = pd.DataFrame(
        [{
            "rows": n_rows,
            "columns": len(df.columns),
            "missing_required_columns": len(missing_cols),
            "issues_detected": len(issues),
        }]
    )

    issues_df = pd.DataFrame(issues)
    return summary, issues_df
