# -*- coding: utf-8 -*-
from __future__ import annotations

from datetime import date, timedelta
import numpy as np
import pandas as pd

from .schema import required_columns


def make_template_csv() -> pd.DataFrame:
    return pd.DataFrame({c: [] for c in required_columns()})


def generate_mock_shifts(n_days: int = 28, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    shifts = ["Day", "Night"]
    areas = ["Paper machine", "Finishing", "Utilities"]
    roles = ["Operator", "Maintenance", "Quality"]

    start = date.today() - timedelta(days=n_days)
    rows = []

    for d in range(n_days):
        day = start + timedelta(days=d)
        for s in shifts:
            for a in areas:
                for r in roles:
                    req = int(rng.integers(3, 10))
                    # scheduled close to req
                    sch = max(0, int(req + rng.integers(-1, 2)))
                    # present lower due to absences
                    present = max(0, int(sch - rng.binomial(2, 0.25)))
                    qual = max(0, int(present - rng.binomial(2, 0.35)))
                    ot = float(max(0, rng.normal(6, 3)))
                    training = int(max(0, rng.binomial(3, 0.35)))
                    incidents = int(max(0, rng.binomial(1, 0.08)))

                    rows.append(
                        {
                            "date": day.isoformat(),
                            "shift": s,
                            "area": a,
                            "role": r,
                            "required_headcount": req,
                            "scheduled_headcount": sch,
                            "present_headcount": present,
                            "qualified_present": min(qual, present),
                            "overtime_hours": round(ot, 1),
                            "training_in_progress": training,
                            "incidents_near_miss": incidents,
                        }
                    )

    df = pd.DataFrame(rows)
    return df
