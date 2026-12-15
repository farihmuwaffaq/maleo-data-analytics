"""Rule-based daily insight generator with optional LLM hook.

Deterministic core: all numbers come from the analytical pipeline (source of truth).
The optional LLM step only rewrites text; it never computes metrics.
Falls back to rule-based template when no LLM is configured.
"""
from __future__ import annotations

import os
from datetime import datetime, timedelta

import pandas as pd

from src.metrics.kpi import ratio


def _fmt(v, nd=2):
    return None if pd.isna(v) else round(float(v), nd)


def generate_daily_insight(fact: pd.DataFrame, p07: dict, p09: dict) -> dict:
    d = fact.copy()
    d["date"] = pd.to_datetime(d["date"])
    latest = d["date"].max()
    cur = d[d["date"] == latest]
    prev_day = d[d["date"] == latest - pd.Timedelta(days=1)]
    week_prev = d[d["date"] == latest - pd.Timedelta(days=7)]

    def block(metric: str) -> dict:
        c = float(cur[metric].sum()) if metric in cur else float("nan")
        p = float(prev_day[metric].sum()) if metric in prev_day else float("nan")
        w = float(week_prev[metric].sum()) if metric in week_prev else float("nan")
        wow = (c - w) / w if w else float("nan")
        return {"current": c, "previous_day": p, "week_ago": w, "day_over_day": _fmt((c - p) / p, 4) if p else None,
                "week_over_week": _fmt(wow, 4)}

    metrics = {m: block(m) for m in ("views", "gmv", "orders", "product_clicks", "engagement_total")}

    # Anomaly: z-score of daily GMV over trailing 30 days
    daily_gmv = d.groupby("date")["gmv"].sum().sort_index().tail(31)
    z = None
    if len(daily_gmv) >= 5:
        mu, sd = daily_gmv.iloc[:-1].mean(), daily_gmv.iloc[:-1].std()
        if sd and sd > 0:
            z = _fmt((daily_gmv.iloc[-1] - mu) / sd, 2)
    is_anomaly = z is not None and abs(z) >= 3

    observations = []
    if metrics["gmv"]["day_over_day"] is not None:
        direction = "increase" if metrics["gmv"]["day_over_day"] > 0 else "decrease"
        observations.append(f"GMV showed a {direction} of {abs(metrics['gmv']['day_over_day']):.1%} day-over-day.")
    if is_anomaly:
        observations.append(f"GMV anomaly detected: z-score {z} against trailing 30 days.")

    top_content = d.nlargest(3, "gmv")[["content_id", "gmv", "views"]].to_dict("records")
    underperform = p07.get("by_product", pd.DataFrame())
    if len(underperform):
        low = underperform[underperform.get("click_to_order_rate", pd.Series(dtype=float)).notna()].nsmallest(3, "click_to_order_rate")
        underperforming_products = low[["product_name", "click_to_order_rate"]].to_dict("records") if "product_name" in low else []
    else:
        underperforming_products = []

    funnel = p09["overall"]
    recommendations = []
    if funnel["click_to_order_rate"] < funnel["ctr"]:
        recommendations.append("Review product page and checkout friction; click-to-order rate is weaker than CTR.")
    if funnel["impression_per_view"] < 0.4:
        recommendations.append("Increase product attachment coverage; impressions per view are below 0.4.")
    if underperforming_products:
        recommendations.append("Investigate low click-to-order products listed in this payload.")

    return {
        "schema": "maleo.daily_kpi_insight/1.0",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "reporting_period": {"date": str(latest.date())},
        "comparison_period": {"previous_day": str((latest - timedelta(days=1)).date())},
        "source_of_truth": "analytical pipeline (silver/gold marts); metrics are pre-computed",
        "observations": observations,
        "metrics": metrics,
        "anomaly": {"detected": bool(is_anomaly), "z_score": z, "threshold": 3},
        "top_content_by_gmv": top_content,
        "underperforming_products": underperforming_products,
        "funnel_overview": {k: _fmt(v, 4) for k, v in funnel.items()},
        "recommendations": recommendations,
        "interpretation_disclaimer": "Observations are factual from synthetic data; interpretations are associative, not causal.",
        "limitations": [
            "Synthetic dataset; no real business conclusions",
            "Aggregate metrics; no user-level funnel",
            "Recommendations are rule-based",
        ],
    }


def format_chat_card(insight: dict) -> dict:
    """JSON payload shape for a chat notification (Lark/AnyCross-compatible generic schema)."""
    return {
        "msg_type": "interactive",
        "card": {
            "header": {"title": {"tag": "plain_text", "content": f"Daily KPI Insight — {insight['reporting_period']['date']}"}},
            "elements": [
                {"tag": "div", "text": {"tag": "lark_md", "content": "\n".join(insight["observations"]) or "No significant change."}},
                {"tag": "div", "text": {"tag": "lark_md", "content": "\n".join(f"- {r}" for r in insight["recommendations"])},
                 },
                {"tag": "note", "elements": [{"tag": "plain_text", "content": "Synthetic data portfolio demo. Metrics from analytical pipeline."}]},
            ],
        },
    }


def optional_llm_rewrite(insight: dict) -> dict:
    """Hook for an LLM rewrite. Requires OPENAI_API_KEY (or any compatible env); never invents numbers.

    ponytail: single provider now; swap the HTTP call when a different gateway is needed.
    """
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        insight["ai_layer"] = {"used": False, "reason": "no LLM configured; rule-based output"}
        return insight
    import json as _json

    import requests

    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [
                    {"role": "system", "content": "Rewrite the 'observations' and 'recommendations' fields for clarity. Do not change any numbers. Return JSON only."},
                    {"role": "user", "content": _json.dumps(insight)},
                ],
                "response_format": {"type": "json_object"},
            },
            timeout=30,
        )
        resp.raise_for_status()
        text = resp.json()["choices"][0]["message"]["content"]
        rewritten = _json.loads(text)
        for key in ("observations", "recommendations"):
            if key in rewritten:
                insight[key] = rewritten[key]
        insight["ai_layer"] = {"used": True}
    except Exception as e:  # noqa: BLE001 - fallback must never break the pipeline
        insight["ai_layer"] = {"used": False, "reason": f"llm error: {e}"}
    return insight
