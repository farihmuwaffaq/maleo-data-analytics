# 08 — Creative & Content Intelligence

Descriptive/associational analysis of creative attributes vs performance on synthetic data. **No causal claims.**

## What it does

- Breakdowns by content pillar, template, caption tonality, footage category, duration bucket, publish hour, supers category, paid/organic: CTR, GPM, engagement rate, click-to-order rate, completion rate.
- Spearman correlation matrix over duration, frames, supers per frame, ER, CTR, GPM, completion rate, click-to-order rate.
- Bootstrap 95% confidence intervals for mean GPM by template, tonality, and pillar.
- IQR outlier detection on GPM.
- Findings with explicit confidence labels and recommended controlled experiments.

## Files

| File | Purpose |
|---|---|
| `src/analysis.py` | Analysis logic + CLI runner |
| `sql/creative_performance.sql` | Reference SQL for the creative mart |
| `notebooks/08_creative_intelligence.ipynb` | Executable demo on small synthetic data |

## Run

```powershell
python projects/08-creative-content-intelligence/src/analysis.py
```

## Caveats

- Small per-group sample sizes limit stability; bootstrap CI is reported to make this visible.
- Duration interacts with content type and pillar; associations are not causal.
