# KPI Calculator Formulas

## Distribution stats

```spreadsheet
=AVERAGE(own_ig!K2:K1001)
=MEDIAN(own_ig!K2:K1001)
=PERCENTILE(own_ig!K2:K1001,0.75)
=PERCENTILE(own_ig!K2:K1001,0.9)
=STDEV(own_ig!K2:K1001)
```

## Projected KPI

```spreadsheet
=$B$14*B10
```

`$B$14` = total post count (not hardcoded), `B10` = KPI per post.

## Lookup patterns

```spreadsheet
=INDEX(test_update_ig!K:K, MATCH($G2, test_update_ig!$G:$G, 0))
=VLOOKUP($G2, test_update_ig!$G:$AC, 5, FALSE)
=XLOOKUP($G2, test_update_ig!$G:$G, test_update_ig!K:K, "")
```

## Engagement & ER

```spreadsheet
IG Organic Engagement = like_count + comments_count + unique_saves + reel_shares
IG Total Reach        = paid_reach + media_reach
IG Total Impressions  = paid_impression + media_impressions
IG Total Engagement   = paid_engagement + like_count + comments_count + unique_saves + reel_shares
IG ER                 = IFERROR(Total Engagement / Total Reach, "")

TikTok Organic Engagement = likes + comments + shares
TikTok Total Reach        = paid_reach + reach
TikTok Total Views        = paid_impression + views
TikTok Total Engagement   = paid_engagement + likes + comments + shares
TikTok ER                 = IFERROR(Total Engagement / Total Reach, "")
```

## Follower growth

```spreadsheet
=IF(P3="","",P3-P2)
```

## QA formulas

```spreadsheet
=COUNTIF($G:$G,$G2)>1
=COUNTBLANK(G2:G1000)
=SUM(AK2:AK1000)
```

## Notes

- Use median as baseline because social performance is outlier-heavy.
- Always document which denominator ER uses (reach, impressions, views, or followers).
- Keep organic and paid separate before computing totals.
