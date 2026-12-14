# Query Builder — Social Listening

## 1. Define purpose

Pick one or more:
- Brand health
- Campaign conversation
- Competitor comparison
- Sentiment / issue detection
- Product/category conversation

Write the business question in one sentence before touching a tool.

## 2. Build query blocks

Combine with OR inside a block, AND across blocks.

```text
(Brand A OR @brand_a OR #BrandACampaign)
AND
(margarine OR "mentega" OR "resep" OR "masak")
AND lang:id
```

Include:
- Brand name variants and common misspellings
- Official handles and campaign hashtags
- Product names and category terms
- Negative keywords for noise (`lowongan`, `jual akun`, etc.)

## 3. Filters

Record explicitly:
- Channels
- Date range (and comparison period if any)
- Language
- Location
- Content type

## 4. Noise removal

Remove:
- Spam, giveaways unrelated to brand, bot-like repeats
- Mentions where the keyword is used in another context
- Duplicates across channels
- Irrelevant promo/affiliate posts

Keep a count of removed mentions and the removal rule used.

## 5. Output template

| Field | Content |
|---|---|
| Purpose | Why listening was done |
| Query and filters | Exact query, channels, dates, language, location |
| Volume | Total mentions, daily/weekly trend, spike moments |
| Sentiment | Positive / Neutral / Negative + representative examples |
| Top topics | Clusters and counts |
| Top keywords | Dominant terms |
| Insight | What it means and what to do next |
| Limitation | Tool history limits, sampling, coverage gaps |
