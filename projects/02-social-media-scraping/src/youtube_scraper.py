"""YouTube public video scraper helpers (yt-dlp based).

Run live scraping locally with yt-dlp installed; in demo mode use synthetic data.
"""
from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from shared.python.helpers import TZ, utc_to_wib


def make_youtube_opts():
    return {
        "quiet": True,
        "skip_download": True,
        "nocheckcertificate": True,
        "extractor_retries": 3,
        "ignore_no_formats_error": True,
        "no_warnings": True,
        "extractor_args": {"youtube": {"player_client": ["android", "web_creator"]}},
    }


def ensure_videos_tab(url: str) -> str:
    url = url.strip()
    if "/@" in url and not url.rstrip("/").endswith("/videos"):
        return url.rstrip("/") + "/videos"
    return url


def ensure_channel_root(url: str) -> str:
    from urllib.parse import urlparse, urlunparse

    try:
        p = urlparse(url)
        if p.netloc in ("www.youtube.com", "youtube.com", "m.youtube.com") and p.path.startswith("/@"):
            root = p.path.split("/")[1]
            return urlunparse((p.scheme, p.netloc, f"/{root}", "", "", ""))
        return url
    except Exception:
        return url


def best_subscriber_value(info: dict):
    for key in ["channel_follower_count", "uploader_subscriber_count"]:
        value = info.get(key)
        if isinstance(value, (int, float)) and value > 0:
            return int(value)
    return None


def to_wib_from_timestamp(ts):
    if ts is None:
        return None, None
    dt_utc = datetime.fromtimestamp(ts, timezone.utc)
    dt_wib = dt_utc.astimezone(TZ)
    return (
        dt_wib.strftime("%Y-%m-%d %H:%M:%S %Z"),
        dt_utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
    )


def scrape_youtube_videos(source_url, max_videos=200):
    """Live scrape via yt-dlp. Requires yt-dlp installed."""
    from tqdm.auto import tqdm
    from yt_dlp import YoutubeDL

    rows = []
    source_url = ensure_videos_tab(source_url)
    with YoutubeDL({**make_youtube_opts(), "extract_flat": True, "playlistend": max_videos}) as ydl:
        playlist = ydl.extract_info(source_url, download=False)
        entries = playlist.get("entries") or []

    with YoutubeDL(make_youtube_opts()) as ydl:
        for entry in tqdm(entries, desc=source_url):
            video_url = entry.get("url") or entry.get("webpage_url")
            if video_url and not str(video_url).startswith("http"):
                video_url = f"https://www.youtube.com/watch?v={video_url}"
            try:
                info = ydl.extract_info(video_url, download=False)
            except Exception as exc:
                rows.append({"video_url": video_url, "scrape_status": "failed", "scrape_notes": str(exc)})
                continue

            timepost, published_at_utc = to_wib_from_timestamp(info.get("timestamp"))
            rows.append({
                "channel": info.get("channel"),
                "channel_id": info.get("channel_id"),
                "channel_url": info.get("channel_url"),
                "video_id": info.get("id"),
                "video_url": info.get("webpage_url"),
                "title": info.get("title"),
                "timepost": timepost,
                "published_at_utc": published_at_utc,
                "duration_sec": info.get("duration"),
                "view_count": info.get("view_count"),
                "like_count": info.get("like_count"),
                "comment_count": info.get("comment_count"),
                "description": info.get("description"),
                "tags": "|".join(info.get("tags") or []),
                "scrape_status": "success",
                "scrape_notes": "",
            })
    return rows


def extract_channel_from_url(url: str) -> dict:
    from yt_dlp import YoutubeDL

    root = ensure_channel_root(url)
    with YoutubeDL(make_youtube_opts()) as ydl:
        info = ydl.extract_info(root, download=False)

    return {
        "channel": info.get("channel") or info.get("uploader"),
        "channel_id": info.get("channel_id") or info.get("uploader_id"),
        "channel_url": info.get("channel_url") or info.get("uploader_url") or root,
        "subscribers": best_subscriber_value(info),
        "total_content": info.get("channel_videos_count"),
        "source_root": root,
        "scraped_at_wib": datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S %Z"),
    }
