# Formula Cheatsheet

Quick reference. Full details in `projects/05-social-media-reporting/spreadsheet/kpi_calculator_formulas.md`.

## Lookup

```spreadsheet
=INDEX(test_update_ig!K:K, MATCH($G2, test_update_ig!$G:$G, 0))
=XLOOKUP($G2, test_update_ig!$G:$G, test_update_ig!K:K, "")
```

## KPI

```spreadsheet
=MEDIAN(own_ig!K2:K1001)
=PERCENTILE(own_ig!K2:K1001,0.75)
=PERCENTILE(own_ig!K2:K1001,0.9)
=STDEV(own_ig!K2:K1001)
```

## ER

```spreadsheet
=IFERROR(total_engagement / total_reach, "")
```

## QA

```spreadsheet
=COUNTIF($G:$G,$G2)>1
=COUNTBLANK(G2:G1000)
```
