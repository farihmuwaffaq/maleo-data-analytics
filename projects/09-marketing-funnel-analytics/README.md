# 09 — Marketing Funnel & Conversion Analytics

Aggregate conversion-proxy analysis on synthetic content-level data: **views → product impressions → product clicks → orders → GMV**.

> Not a unique-user event funnel. No event-level user tracking exists in this dataset; ratios are aggregate proxies.

## What it does

- Overall funnel stages and step conversion rates (impressions per view, CTR, click-to-order, GMV per view).
- Breakdowns by product, content pillar, creator, campaign, content objective.
- Median-split segments (high/low views × high/low click-to-order, CTR × order rate, GMV × refund rate, engagement × GPM).
- Bottleneck findings and recommendations.

## Files

| File | Purpose |
|---|---|
| `src/analysis.py` | Analysis logic + CLI runner |
| `sql/funnel_steps.sql` | Reference SQL for aggregate funnel steps by dimension |
| `notebooks/09_funnel_analysis.ipynb` | Executable demo on small synthetic data |

## Run

```powershell
python projects/09-marketing-funnel-analytics/src/analysis.py
```
