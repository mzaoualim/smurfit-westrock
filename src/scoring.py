# -*- coding: utf-8 -*-
from __future__ import annotations

import numpy as np
import pandas as pd


def score_shifts(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    req = pd.to_numeric(out.get("required_headcount"), errors="coerce").fillna(0)
    pres = pd.to_numeric(out.get("present_headcount"), errors="coerce").fillna(0)
    qual = pd.to_numeric(out.get("qualified_present"), errors="coerce").fillna(0)
    ot = pd.to_numeric(out.get("overtime_hours"), errors="coerce").fillna(0)
    inc = pd.to_numeric(out.get("incidents_near_miss"), errors="coerce").fillna(0)
    training = pd.to_numeric(out.get("training_in_progress"), errors="coerce").fillna(0)

    shortfall = (req - pres).clip(lower=0)
    qual_ratio = (qual / pres.replace(0, np.nan)).fillna(0)

    scores = []
    tiers = []
    actions = []
    reasons = []

    for i in range(len(out)):
        s = 0
        rs = []

        if shortfall.iloc[i] > 0:
            pts = int(min(shortfall.iloc[i] * 15, 45))
            s += pts
            rs.append("HEADCOUNT_GAP")

        if pres.iloc[i] > 0:
            if qual_ratio.iloc[i] < 0.6:
                s += 25
                rs.append("LOW_QUAL_RATIO")
            elif qual_ratio.iloc[i] < 0.8:
                s += 15
                rs.append("LOW_QUAL_RATIO")

        if ot.iloc[i] >= 20:
            s += 15
            rs.append("OVERTIME_HIGH")
        elif ot.iloc[i] >= 10:
            s += 8
            rs.append("OVERTIME_HIGH")

        if inc.iloc[i] >= 1:
            s += 10
            rs.append("INCIDENT_FLAG")

        if shortfall.iloc[i] > 0 and training.iloc[i] == 0:
            s += 8
            rs.append("TRAINING_GAP")

        s = int(np.clip(s, 0, 100))

        if s < 25:
            tier = "Faible"
        elif s < 50:
            tier = "Moyen"
        elif s < 75:
            tier = "Élevé"
        else:
            tier = "Critique"

        # action (explainable)
        if tier == "Critique":
            action = "add_coverage" if shortfall.iloc[i] > 0 else "reassign_qualified"
        elif tier == "Élevé":
            if shortfall.iloc[i] > 0:
                action = "add_coverage"
            elif qual_ratio.iloc[i] < 0.8:
                action = "reassign_qualified"
            else:
                action = "reduce_overtime"
        elif tier == "Moyen":
            action = "accelerate_training" if training.iloc[i] == 0 else "monitor"
        else:
            action = "monitor"

        scores.append(s)
        tiers.append(tier)
        actions.append(action)
        reasons.append(";".join(rs[:5]) if rs else "—")

    out["risk_score"] = scores
    out["risk_tier"] = tiers
    out["recommended_action"] = actions
    out["reason_codes"] = reasons
    out["headcount_gap"] = shortfall.astype(int)
    out["qualified_ratio"] = (qual_ratio * 100).round(0)

    return out


def make_action_list(df_scored: pd.DataFrame, top_n: int = 60) -> pd.DataFrame:
    cols = [
        "date",
        "shift",
        "area",
        "role",
        "required_headcount",
        "present_headcount",
        "qualified_present",
        "headcount_gap",
        "qualified_ratio",
        "overtime_hours",
        "incidents_near_miss",
        "training_in_progress",
        "risk_score",
        "risk_tier",
        "recommended_action",
        "reason_codes",
    ]
    existing = [c for c in cols if c in df_scored.columns]
    df_sorted = df_scored.sort_values(by=["risk_score", "headcount_gap", "overtime_hours"], ascending=[False, False, False])
    return df_sorted[existing].head(top_n).reset_index(drop=True)
