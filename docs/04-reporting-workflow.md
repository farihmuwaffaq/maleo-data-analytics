# 04 — Reporting Workflow

## Monthly report workflow

1. **Lock period and cut-off** — monthly data is typically cut off on the 7th.
2. **Refresh raw data** — run the Apps Script daily job (project 01) to populate `update_*` sheets.
3. **Update Instagram** — copy period rows from `update_own_ig_db` to the `instagram` working sheet; pull performance via lookup formulas on `shortcode`.
4. **Update TikTok** — copy period rows from `update_own_tiktok_db` to `tiktok`; lookup on `media_permalink`.
5. **Label content** — request EP, Campaign_Name, Campaign_Phase labels from content/admin team; place manual columns to the right of DB columns.
6. **Format Facebook and X** — download Metricool CSVs and run the formatter (project 05).
7. **Update follower sheets** — `ig_followers`, `tt_followers`.
8. **Competitor data** — run SQL templates (project 04) for competitor followers and content.
9. **Build report input** — one spreadsheet per report with sheets for own content, followers, audience, competitors.
10. **Generate summary** — run KPI calculator and summary tables.
11. **Draft deck + QA** — validate numbers, labels, visuals, narrative.
12. **Internal review + revise** — then client meeting.

## Campaign report workflow

Same pipeline, plus:
- Campaign-specific timeframe and labels (Campaign_Name, Campaign_Phase, Content_Source, Amplification_Type, Content_Role).
- Paid media data (Meta/TikTok Ads): reach, impressions, clicks, engagement, spend.
- KOL data by tier, role, phase (project 06).
- Buzzer/clipper/publisher amplification.
- Digital activity submissions and event data.
- Social listening (project 03).
- Phase summary: contribution and KPI achievement per phase.

## Report structure (generic)

```text
Cover → Agenda → Executive Summary → Funnel sections (Awareness / Consideration / Conversion)
→ Competitor Analysis → Learning & Recommendations → Appendix
```

## QA before sharing

- Data completeness, period cut-off correct.
- Labels complete and validated.
- Metric consistency across sheets, charts, and narrative.
- MoM/KPI percentages checked.
- Narrative answers: what happened, why, impact, next step.
