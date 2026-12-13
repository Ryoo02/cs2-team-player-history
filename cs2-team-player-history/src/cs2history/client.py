"""Minimal, polite client for Liquipedia's MediaWiki API (Counter-Strike wiki).

Rules from Liquipedia's API terms of use that this client follows:
- identifying User-Agent with contact info
- gzip enabled
- at most 1 request every 2 seconds
- results cached on disk so the same page is never fetched twice
"""

import hashlib
import json
import time
from pathlib import Path

import requests

API_URL = "https://liquipedia.net/counterstrike/api.php"
MIN_INTERVAL = 2.1  # seconds between requests
CACHE_DIR = Path(__file__).resolve().parents[2] / "data" / "cache"


class LiquipediaClient:
    def __init__(self, user_agent: str, cache_ttl_hours: float = 24):
        # Example: "CS2TeamPlayerHistory/0.1 (https://github.com/Ryoo02/cs2-team-player-history; you@example.com)"
        self.session = requests.Session()
        self.session.headers.update(
            {"User-Agent": user_agent, "Accept-Encoding": "gzip"}
        )
        self.cache_ttl = cache_ttl_hours * 3600
        self._last_request = 0.0
        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def _cache_path(self, params: dict) -> Path:
        key = hashlib.sha256(json.dumps(params, sort_keys=True).encode()).hexdigest()
        return CACHE_DIR / f"{key}.json"

    def _get(self, params: dict) -> dict:
        path = self._cache_path(params)
        if path.exists() and time.time() - path.stat().st_mtime < self.cache_ttl:
            return json.loads(path.read_text(encoding="utf-8"))

        wait = MIN_INTERVAL - (time.time() - self._last_request)
        if wait > 0:
            time.sleep(wait)

        resp = self.session.get(API_URL, params={**params, "format": "json"}, timeout=30)
        self._last_request = time.time()
        resp.raise_for_status()
        data = resp.json()
        path.write_text(json.dumps(data), encoding="utf-8")
        return data

    def get_wikitext(self, title: str) -> str:
        """Return the raw wikitext of a page, e.g. 'Team Vitality'."""
        data = self._get(
            {
                "action": "query",
                "prop": "revisions",
                "rvprop": "content",
                "rvslots": "main",
                "titles": title,
                "redirects": 1,
            }
        )
        page = next(iter(data["query"]["pages"].values()))
        if "revisions" not in page:
            raise LookupError(f"Page not found: {title}")
        return page["revisions"][0]["slots"]["main"]["*"]
