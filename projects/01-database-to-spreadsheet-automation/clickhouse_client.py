"""ClickHouse HTTP client shared by Apps Script equivalent (Python mirror for testing)."""
from __future__ import annotations

import base64
import json
import os

import pandas as pd
import requests


def get_ch_config():
    host = os.environ.get("CH_HOST")
    db = os.environ.get("CH_DB")
    user = os.environ.get("CH_USER")
    password = os.environ.get("CH_PASS")
    port = os.environ.get("CH_HTTP_PORT", "8443")
    if not all([host, db, user, password]):
        raise RuntimeError(
            "CH config incomplete. Set CH_HOST, CH_DB, CH_USER, CH_PASS (and optional CH_HTTP_PORT)."
        )
    return {
        "base_url": f"https://{host}:{port}/?database={db}",
        "user": user,
        "password": password,
    }


def query_json(sql: str, cfg: dict | None = None, timeout: int = 60) -> pd.DataFrame:
    """Run SQL against ClickHouse HTTP API and return a DataFrame."""
    cfg = cfg or get_ch_config()
    final_sql = sql.strip() + "\nFORMAT JSON"
    auth = base64.b64encode(f"{cfg['user']}:{cfg['password']}".encode()).decode()
    resp = requests.post(
        cfg["base_url"],
        data=final_sql.encode("utf-8"),
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "text/plain; charset=utf-8",
        },
        timeout=timeout,
    )
    if not (200 <= resp.status_code < 300):
        raise RuntimeError(f"ClickHouse HTTP error {resp.status_code}: {resp.text}")
    payload = json.loads(resp.text)
    headers = [m["name"] for m in payload.get("meta", [])]
    return pd.DataFrame(payload.get("data", []), columns=headers)
