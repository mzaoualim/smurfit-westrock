# -*- coding: utf-8 -*-
from __future__ import annotations

import pandas as pd


def required_columns() -> list[str]:
    return [
        "date",
        "shift",
        "area",
        "role",
        "required_headcount",
        "scheduled_headcount",
        "present_headcount",
        "qualified_present",
        "overtime_hours",
        "training_in_progress",
        "incidents_near_miss",
    ]


def field_specs() -> dict:
    return {
        "date": "Date (YYYY-MM-DD)",
        "shift": "Quart (Day/Night)",
        "area": "Zone/atelier",
        "role": "Rôle",
        "required_headcount": "Effectif requis",
        "scheduled_headcount": "Effectif planifié",
        "present_headcount": "Présents",
        "qualified_present": "Présents qualifiés",
        "overtime_hours": "Heures supplémentaires (quart)",
        "training_in_progress": "Personnes en formation (proxy)",
        "incidents_near_miss": "Incidents / near‑miss (proxy)",
    }


def standardize_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    if df is None or df.empty:
        return df, {}
    rename = {}
    # common synonyms
    syn = {
        "shift_name": "shift",
        "work_area": "area",
        "req": "required_headcount",
        "required": "required_headcount",
        "scheduled": "scheduled_headcount",
        "present": "present_headcount",
        "qualified": "qualified_present",
    }
    for c in df.columns:
        lc = str(c).strip()
        if lc in syn:
            rename[c] = syn[lc]
    out = df.rename(columns=rename)
    return out, rename
