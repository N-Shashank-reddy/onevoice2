"""Data sources: one small interface per service that returns items plus an honest provenance label.

Every service asks for its items through `fetch()` and gets back a `SourceResult`:

    SourceResult(items=[...], source="live" | "sample", as_of=<ISO-8601>, note=<one line for the user>)

Live data is only ever read from a URL the operator of this deployment configures themselves
(LIVE_*_URL env vars) - an official or otherwise permitted API they are allowed to use. Nothing here scrapes a
website, and no third-party endpoint is hard-coded. If no URL is configured, or the call fails, times out or
returns something unexpected, we fall back to the bundled sample data and SAY SO (`source="sample"`).

Why there is no built-in live source (investigated 2026-12-11, documented in the audit log):
  * Mobile tariffs  - Jio / Airtel / Vi / BSNL publish prices on their own sites and apps; none offers a free public
                      tariff API, and their terms do not permit scraping. Reseller/recharge aggregator APIs are
                      commercial and need a signed merchant agreement.
  * DTH packs       - same picture for Sun Direct and the other DTH operators.
  * Cinema showtimes- BookMyShow / District terms forbid automated collection; there is no open showtime API for
                      Indian cinemas. Individual chains do not publish one either.
  * Bus availability- RedBus/AbhiBus APIs are partner-only; the state RTCs (TGSRTC, APSRTC, KSRTC) have online
                      booking but no public open-data endpoint for live seat availability.
So this prototype ships *sample* data for all four services and labels it everywhere, which is what the project's
honesty rules require. A deployment that signs up with a permitted provider can point the LIVE_*_URL env var at it
(or at its own proxy) without changing any code.

Expected live response shape (kept deliberately simple):  {"items": [ ... ]}  or a bare JSON list.
The items must use the same field names as the sample files, because the backend - not the feed - decides prices.
"""
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Optional

import httpx

from ..config import Settings

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

SAMPLE = "sample"
LIVE = "live"


@dataclass
class SourceResult:
    items: list
    source: str = SAMPLE
    as_of: Optional[str] = None
    note: str = ""
    live_error: Optional[str] = None
    meta: dict = field(default_factory=dict)

    @property
    def is_live(self) -> bool:
        return self.source == LIVE

    def public(self) -> dict:
        """The provenance block the UI shows next to the options."""
        return {"source": self.source, "as_of": self.as_of, "note": self.note, "live_error": self.live_error}


@lru_cache(maxsize=8)
def load_json(filename: str):
    return json.loads((DATA_DIR / filename).read_text(encoding="utf-8"))


_CACHE: dict = {}
_CACHE_TTL = 300  # seconds; be polite to whatever API an operator points us at


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _cache_get(key):
    hit = _CACHE.get(key)
    if hit and time.time() - hit[0] < _CACHE_TTL:
        return hit[1]
    return None


def _cache_put(key, value):
    if len(_CACHE) > 64:
        _CACHE.clear()
    _CACHE[key] = (time.time(), value)


def _try_live(url: str, params: dict, timeout: float):
    """GET the configured endpoint. Returns a list of items, or raises."""
    r = httpx.get(url, params=params, timeout=timeout, headers={"Accept": "application/json"})
    r.raise_for_status()
    body = r.json()
    items = body.get("items") if isinstance(body, dict) else body
    if not isinstance(items, list) or not items:
        raise ValueError("live source returned no usable items")
    return items


def fetch(service_key: str, sample_items: list, settings: Settings, params: Optional[dict] = None,
          sample_note: str = "") -> SourceResult:
    """The one entry point every service uses. Falls back to `sample_items` on any problem, and never raises."""
    params = params or {}
    url = (settings.live_source_urls or {}).get(service_key, "")
    sample = SourceResult(items=sample_items, source=SAMPLE, as_of=None, note=sample_note)
    if not url:
        return sample

    key = (service_key, url, json.dumps(params, sort_keys=True, default=str))
    cached = _cache_get(key)
    if cached is not None:
        return cached
    try:
        items = _try_live(url, params, settings.live_source_timeout)
        out = SourceResult(items=items, source=LIVE, as_of=_now_iso(),
                           note="", meta={"url_host": httpx.URL(url).host})
    except Exception as exc:  # network error, bad JSON, non-200, empty list - all mean "use the sample data"
        out = SourceResult(items=sample_items, source=SAMPLE, as_of=None, note=sample_note,
                           live_error=f"{type(exc).__name__}: live source unavailable, showing sample data")
    _cache_put(key, out)
    return out
