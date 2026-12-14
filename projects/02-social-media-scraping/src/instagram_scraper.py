"""Instagram public scraping helpers (instaloader based)."""
from __future__ import annotations

import time
from datetime import datetime

import pandas as pd

from shared.python.helpers import TZ


def get_instagram_performance_by_date(username, start_date, end_date, loader=None, sleep_sec=2):
    """Scrape public Instagram posts by date range using Instaloader."""
    import instaloader

    loader = loader or instaloader.Instaloader()
    profile = instaloader.Profile.from_username(loader.context, username)

    rows = []
    for post in profile.get_posts():
        post_date = post.date_local.replace(tzinfo=None)
        if post_date > end_date:
            continue
        if post_date < start_date:
            break

        rows.append({
            "username": username,
            "shortcode": post.shortcode,
            "content_url": f"https://www.instagram.com/p/{post.shortcode}/",
            "date": post_date,
            "caption": post.caption,
            "likes": post.likes,
            "comments": post.comments,
            "is_video": post.is_video,
            "video_views": post.video_view_count if post.is_video else None,
            "typename": post.typename,
        })
        time.sleep(sleep_sec)

    return pd.DataFrame(rows).sort_values("date", ascending=True)


def get_instagram_followers(usernames, loader=None, sleep_sec=3):
    """Snapshot followers for a list of public IG handles."""
    import instaloader

    loader = loader or instaloader.Instaloader()
    rows = []
    for username in usernames:
        try:
            profile = instaloader.Profile.from_username(loader.context, username)
            rows.append({
                "username": username,
                "followers": profile.followers,
                "following": profile.followees,
                "total_posts": profile.mediacount,
                "scrape_status": "success",
                "scrape_notes": "",
            })
        except Exception as exc:
            rows.append({
                "username": username,
                "followers": None,
                "following": None,
                "total_posts": None,
                "scrape_status": "failed",
                "scrape_notes": str(exc),
            })
        time.sleep(sleep_sec)
    return pd.DataFrame(rows)
