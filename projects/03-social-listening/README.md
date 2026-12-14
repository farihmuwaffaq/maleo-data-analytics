# 03 — Social Listening

Workflow, templates, and a runnable demo for social listening analysis: query design → noise removal → sentiment/topic summary → insight.

## Files

| Path | Purpose |
|---|---|
| `workflow/query_builder.md` | Build query blocks, filters, and output template |
| `workflow/noise_removal.md` | Noise rules, topic clusters, insight format |
| `workflow/insight_template.md` | Fill-in template for each listening request |
| `examples/dummy_social_listening_output.csv` | Anonymized sample mentions |
| `notebooks/01_demo_social_listening.ipynb` | Runnable demo: synthetic mentions → summary + Excel |

## Workflow

1. Confirm purpose: brand health, campaign, competitor, sentiment, or issue.
2. Define period and channels; do not over-scope.
3. Build query with keyword variants, hashtags, handles, context words.
4. Filter channel, date, language, location.
5. Remove noise: spam, duplicates, unrelated keyword use.
6. Export mentions + screenshots/charts.
7. Cluster topics, label sentiment, pull representative examples.
8. Write insight: what happened, why, impact, next action.
9. Document limitations (tool history window, coverage).

## Tools referenced in workflow docs

Any listening tool works (e.g. Sprinklr, Brand24, Hootsuite). This repo does not include client tool credentials or raw exports. The demo uses synthetic data.

## Important

- Never publish raw client mentions, usernames, or screenshots without anonymization.
- Always state the limitation if data only covers a short window.
