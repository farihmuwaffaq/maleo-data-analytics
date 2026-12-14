"""X/Twitter post scraping helpers (snscrape based, optional)."""
from __future__ import annotations

import re
from datetime import datetime, timezone

import pandas as pd

from shared.python.helpers import TZ


def extract_x_username(url: str):
    if not url:
        return None
    value = url.strip()
    if value.startswith("@"):
        return value[1:]
    match = re.search(r"(?:x|twitter)\.com/([^/?#]+)", value, re.IGNORECASE)
    return match.group(1) if match else value


def within_date_range(dt, date_from=None, date_to=None):
    if date_from and dt.date() < datetime.fromisoformat(date_from).date():
        return False
    if date_to and dt.date() >= datetime.fromisoformat(date_to).date():
        return False
    return True


def to_wib(dt_utc):
    if dt_utc is None:
        return None, None
    if dt_utc.tzinfo is None:
        dt_utc = dt_utc.replace(tzinfo=timezone.utc)
    dt_local = dt_utc.astimezone(TZ)
    return (
        dt_local.strftime("%Y-%m-%d %H:%M:%S %Z"),
        dt_utc.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    )


def scrape_x_user(username, limit=300, cookies=None, include_replies=False,
                  include_retweets=False, date_from=None, date_to=None):
    """Live scrape via snscrape. snscrape often breaks when X changes access."""
    import snscrape.modules.twitter as sntwitter

    scraper = sntwitter.TwitterUserScraper(username=username, cookies=cookies)
    rows = []
    count = 0

    for tweet in scraper.get_items():
        if date_from or date_to:
            if not within_date_range(tweet.date, date_from, date_to):
                continue

        is_reply = tweet.inReplyToTweetId is not None
        is_retweet = hasattr(tweet, "retweetedTweet") and tweet.retweetedTweet is not None
        if not include_replies and is_reply:
            continue
        if not include_retweets and is_retweet:
            continue

        time_wib, time_utc = to_wib(tweet.date)
        media_urls = []
        if tweet.media:
            for media in tweet.media:
                url = getattr(media, "fullUrl", None) or getattr(media, "previewUrl", None)
                if url:
                    media_urls.append(url)

        rows.append({
            "username": username,
            "tweet_id": tweet.id,
            "tweet_url": f"https://x.com/{username}/status/{tweet.id}",
            "timepost": time_wib,
            "published_at_utc": time_utc,
            "content": tweet.rawContent,
            "reply_count": getattr(tweet, "replyCount", None),
            "retweet_count": getattr(tweet, "retweetCount", None),
            "like_count": getattr(tweet, "likeCount", None),
            "quote_count": getattr(tweet, "quoteCount", None),
            "view_count": getattr(tweet, "viewCount", None),
            "media_urls": "|".join(media_urls) if media_urls else None,
            "hashtags": "|".join(getattr(tweet, "hashtags", []) or []),
            "is_reply": is_reply,
            "is_retweet": is_retweet,
        })
        count += 1
        if isinstance(limit, int) and count >= limit:
            break
    return rows
