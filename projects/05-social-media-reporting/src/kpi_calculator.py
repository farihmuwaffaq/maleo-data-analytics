"""KPI calculator: baseline (median), target (P75), stretch (P90), projection."""
from __future__ import annotations

import numpy as np
import pandas as pd


def kpi_summary(values: pd.Series) -> dict:
    """Return core KPI distribution stats for a metric series."""
    s = pd.to_numeric(values, errors="coerce").dropna()
    if s.empty:
        return {
            "count": 0, "average": np.nan, "median": np.nan,
            "p75": np.nan, "p90": np.nan, "std": np.nan,
        }
    return {
        "count": int(s.count()),
        "average": float(s.mean()),
        "median": float(s.median()),
        "p75": float(s.quantile(0.75)),
        "p90": float(s.quantile(0.90)),
        "std": float(s.std(ddof=1)) if len(s) > 1 else np.nan,
    }


def project_kpi(kpi_per_post: float, total_post: int) -> float:
    return float(kpi_per_post) * int(total_post)
