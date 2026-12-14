# 05 — Quality Control

Checklists applied before data is used in a report or deck.

## Data preparation QC

- [ ] Period and cut-off date written clearly.
- [ ] Own channel data matches period; no duplicate content.
- [ ] Timezone `Asia/Jakarta`; end boundary exclusive.
- [ ] Content without a readable date isolated in `validation_unknown_date`.
- [ ] Duplicate `content_url` / `content_id` checked.
- [ ] `follower_count` missing values patched manually if needed, then ER recalculated.
- [ ] `er_by_followers` and `er_by_views` checked for zero/empty denominators.
- [ ] Top content sanity-checked (not mixed across brands).
- [ ] Scrape log reviewed; failed URLs retried or documented.
- [ ] No cookies, tokens, or personal paths in final output.

## Spreadsheet QC

- [ ] Manual columns are to the right of DB columns before running Apps Script.
- [ ] Row counts after refresh look sane; headers unchanged.
- [ ] Lookup keys (`shortcode`, `media_permalink`, `content_id`) not blank, not duplicated.
- [ ] Formulas filled down to all active rows.
- [ ] ER uses `IFERROR` / zero-denominator guard.
- [ ] Paid and organic metrics separated before totals.
- [ ] KPI uses median baseline, P75 target, P90 stretch.

## Report / deck QC

- [ ] All main sheets filled; no dates outside period.
- [ ] Labels complete (EP, Campaign_Name, Campaign_Phase, plus campaign labels).
- [ ] Reach, views, impressions, engagement, ER, follower growth consistent across sheets, charts, and narrative.
- [ ] MoM / KPI / contribution percentages checked.
- [ ] Visual evidence included (thumbnails, screenshots, activity proof).
- [ ] Narrative explains what happened, why, impact, and next step.
- [ ] Competitor benchmark includes what the brand can learn, not only competitor numbers.
- [ ] Deck reviewed internally before client presentation.
