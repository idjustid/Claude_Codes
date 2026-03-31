"""
Fetches and deduplicates AI news stories from RSS feeds.
"""

import hashlib
import json
import logging
from datetime import datetime, timezone, timedelta
from typing import Dict, List, Optional, Set

import feedparser
import httpx

logger = logging.getLogger(__name__)


def _content_hash(title: str, url: str) -> str:
    """Stable dedup key from title + url."""
    raw = f"{title.lower().strip()}|{url.strip()}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def _parse_date(entry) -> datetime:
    """Extract publish date from feed entry, fall back to now."""
    for field in ("published_parsed", "updated_parsed"):
        t = getattr(entry, field, None)
        if t:
            try:
                return datetime(*t[:6], tzinfo=timezone.utc)
            except Exception:
                pass
    return datetime.now(timezone.utc)


def fetch_source(source: Dict, cutoff_hours: int = 48, timeout: int = 15) -> List[Dict]:
    """
    Fetch stories from a single RSS source.

    Returns list of story dicts with keys:
      id, title, url, summary, source_name, source_weight, category, published_at
    """
    stories = []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=cutoff_hours)

    try:
        resp = httpx.get(source["url"], timeout=timeout, follow_redirects=True)
        resp.raise_for_status()
        feed = feedparser.parse(resp.text)
    except Exception as e:
        logger.warning(f"Failed to fetch {source['name']}: {e}")
        return stories

    for entry in feed.entries:
        title = getattr(entry, "title", "").strip()
        url = getattr(entry, "link", "").strip()
        if not title or not url:
            continue

        pub_date = _parse_date(entry)
        if pub_date < cutoff:
            continue

        summary = (
            getattr(entry, "summary", "")
            or getattr(entry, "description", "")
            or ""
        ).strip()
        # Strip HTML tags from summary
        import re
        summary = re.sub(r"<[^>]+>", " ", summary).strip()
        summary = " ".join(summary.split())[:500]

        stories.append(
            {
                "id": _content_hash(title, url),
                "title": title,
                "url": url,
                "summary": summary,
                "source_name": source["name"],
                "source_weight": source["weight"],
                "category": source["category"],
                "published_at": pub_date.isoformat(),
            }
        )

    logger.info(f"Fetched {len(stories)} stories from {source['name']}")
    return stories


def fetch_all(sources: List[Dict], cutoff_hours: int = 48) -> List[Dict]:
    """
    Fetch from all sources, deduplicate by content hash.
    Returns unique stories sorted by source_weight desc then recency desc.
    """
    seen_ids: Set[str] = set()
    all_stories: List[Dict] = []

    for source in sources:
        for story in fetch_source(source, cutoff_hours=cutoff_hours):
            if story["id"] not in seen_ids:
                seen_ids.add(story["id"])
                all_stories.append(story)

    # Sort: source_weight × recency (stories published earlier get lower score)
    now = datetime.now(timezone.utc)

    def score(s: dict) -> float:
        try:
            age_hours = (now - datetime.fromisoformat(s["published_at"])).total_seconds() / 3600
        except Exception:
            age_hours = 24
        recency_score = max(0.0, 1.0 - age_hours / cutoff_hours)
        return s["source_weight"] * 0.6 + recency_score * 0.4

    all_stories.sort(key=score, reverse=True)
    logger.info(f"Total unique stories after dedup: {len(all_stories)}")
    return all_stories


def save_stories(stories: List[Dict], path: str) -> None:
    with open(path, "w") as f:
        json.dump(
            {
                "fetched_at": datetime.now(timezone.utc).isoformat(),
                "count": len(stories),
                "stories": stories,
            },
            f,
            indent=2,
        )
    logger.info(f"Saved {len(stories)} stories to {path}")
