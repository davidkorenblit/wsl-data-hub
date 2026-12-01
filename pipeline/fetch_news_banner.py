#!/usr/bin/env python3
"""
WSL Data Hub - Daily Women's Football News Banner Fetcher
=========================================================
Fetches recent women's football headlines from curated RSS feeds,
deduplicates overlapping stories across outlets, selects the top items,
and writes `_data/news_banner.json` for the site's top news ticker.

Zero external API keys required (pure Python stdlib + RSS feeds).

Usage:
    python pipeline/fetch_news_banner.py
    python pipeline/fetch_news_banner.py --hours 24 --max-items 8
    python pipeline/fetch_news_banner.py --dry-run
"""

from __future__ import annotations

import argparse
import html
import json
import logging
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "_data" / "news_banner.json"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("NewsBannerFetcher")

# Curated dedicated women's football RSS feeds (ordered by reliability/priority)
RSS_FEEDS: List[Dict[str, str]] = [
    {
        "source": "BBC Sport",
        "short_tag": "BBC SPORT",
        "url": "https://feeds.bbci.co.uk/sport/football/womens/rss.xml",
    },
    {
        "source": "The Guardian",
        "short_tag": "GUARDIAN",
        "url": "https://www.theguardian.com/football/womensfootball/rss",
    },
    {
        "source": "SheKicks",
        "short_tag": "SHEKICKS",
        "url": "https://shekicks.net/feed/",
    },
    {
        "source": "The Equalizer",
        "short_tag": "EQUALIZER",
        "url": "https://equalizersoccer.com/feed/",
    },
    {
        "source": "Her Football Hub",
        "short_tag": "HER FOOTBALL",
        "url": "https://herfootballhub.com/feed/",
    },
]

# Lightweight keyword -> badge tag rules (checked in order, case-insensitive)
TAG_RULES: List[Tuple[str, str]] = [
    (r"\barsenal\b", "ARSENAL"),
    (r"\bchelsea\b", "CHELSEA"),
    (r"\bman(?:chester)?\s*city\b", "MAN CITY"),
    (r"\bman(?:chester)?\s*(?:utd|united)\b", "MAN UTD"),
    (r"\b(?:tottenham|spurs)\b", "SPURS"),
    (r"\bliverpool\b", "LIVERPOOL"),
    (r"\baston villa\b", "ASTON VILLA"),
    (r"\bbrighton\b", "BRIGHTON"),
    (r"\beverton\b", "EVERTON"),
    (r"\bwest ham\b", "WEST HAM"),
    (r"\bleicester\b", "LEICESTER"),
    (r"\blondon city lionesses\b", "LCL"),
    (r"\b(?:wsl|women'?s super league)\b", "WSL"),
    (r"\b(?:uwcl|champions league)\b", "UWCL"),
    (r"\bnwsl\b", "NWSL"),
    (r"\b(?:lionesses|england)\b", "ENGLAND"),
    (r"\buswnt\b", "USWNT"),
    (r"\b(?:world cup|wwc)\b", "WORLD CUP"),
    (r"\b(?:euro 202\d|euros)\b", "EUROS"),
    (r"\b(?:barcelona|barca|liga f)\b", "LIGA F"),
    (r"\b(?:lyon|psg|premiere ligue)\b", "FRANCE"),
    (r"\b(?:bayern|wolfsburg|frauen-bundesliga|bundesliga)\b", "GERMANY"),
    (r"\b(?:transfer|sign(?:s|ed|ing)?|loan|contract|free agent)\b", "TRANSFERS"),
]

# Common stop words ignored during fuzzy headline deduplication
STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has",
    "have", "in", "into", "is", "it", "its", "of", "on", "or", "over", "s",
    "t", "that", "the", "their", "to", "up", "vs", "v", "with", "women",
    "womens", "woman", "football", "soccer", "after", "before", "will", "new",
}

USER_AGENT = "Mozilla/5.0 (compatible; WSLDataHubNewsBot/1.0; +https://github.com)"


@dataclass
class NewsItem:
    title: str
    url: str
    source: str
    default_tag: str
    published_at: datetime
    feed_priority: int

    @property
    def tag(self) -> str:
        return infer_tag(self.title, self.default_tag)


def build_ssl_context() -> ssl.SSLContext:
    """Create a verified SSL context compatible with both Linux CI and local Windows stores."""
    ctx = ssl.create_default_context()
    # Python 3.13 enables VERIFY_X509_STRICT by default, which can reject
    # some local/ISP root CAs missing optional extensions while still verifying the chain.
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return ctx


def clean_text(raw: str) -> str:
    """Decode HTML entities, strip tags, and normalize whitespace."""
    text = html.unescape(raw or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def truncate_headline(text: str, max_len: int = 140) -> str:
    """Trim excessively long headlines cleanly on a word boundary."""
    if len(text) <= max_len:
        return text
    trimmed = text[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-–—")
    return f"{trimmed}…"


def infer_tag(title: str, fallback: str) -> str:
    """Assign a short topic/team tag from the headline, falling back to the outlet."""
    for pattern, tag in TAG_RULES:
        if re.search(pattern, title, flags=re.IGNORECASE):
            return tag
    return fallback


def canonicalize_url(url: str) -> str:
    """Normalize URL for exact duplicate detection (strip tracking query params)."""
    parsed = urllib.parse.urlsplit(url.strip())
    path = parsed.path.rstrip("/")
    return f"{parsed.netloc.lower()}{path}"


def title_tokens(title: str) -> set[str]:
    """Extract normalized content words for fuzzy cross-outlet deduplication."""
    words = re.findall(r"[a-z0-9]+", title.lower())
    return {w for w in words if len(w) > 2 and w not in STOP_WORDS}


def is_similar_title(title_a: str, title_b: str, threshold: float = 0.52) -> bool:
    """Return True if two headlines likely describe the same story."""
    tokens_a = title_tokens(title_a)
    tokens_b = title_tokens(title_b)
    if not tokens_a or not tokens_b:
        return title_a.lower() == title_b.lower()
    intersection = len(tokens_a & tokens_b)
    union = len(tokens_a | tokens_b)
    jaccard = intersection / union
    # Also catch subset headlines (e.g., short headline vs longer version)
    min_len = min(len(tokens_a), len(tokens_b))
    overlap = intersection / min_len if min_len >= 3 else 0.0
    return jaccard >= threshold or overlap >= 0.75


def parse_datetime(raw: Optional[str]) -> Optional[datetime]:
    """Parse RFC 2822 (RSS pubDate) or ISO 8601 (Atom updated/published) timestamps."""
    if not raw:
        return None
    value = raw.strip()
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except (TypeError, ValueError):
        pass

    # ISO 8601 fallback
    iso_candidate = value.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(iso_candidate)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def _find_child_text(elem: ET.Element, tag_names: Sequence[str]) -> str:
    """Find text of the first matching child element (namespace-agnostic)."""
    for child in elem:
        local = child.tag.split("}", 1)[-1].lower()
        if local in tag_names and child.text:
            return child.text.strip()
    return ""


def _find_atom_link(elem: ET.Element) -> str:
    """Extract href from an Atom <link> element."""
    fallback = ""
    for child in elem:
        local = child.tag.split("}", 1)[-1].lower()
        if local == "link":
            href = (child.attrib.get("href") or "").strip()
            rel = (child.attrib.get("rel") or "alternate").lower()
            if href and rel == "alternate":
                return href
            if href and not fallback:
                fallback = href
            if not href and child.text:
                fallback = child.text.strip()
    return fallback


def parse_feed_xml(
    xml_bytes: bytes,
    source: str,
    short_tag: str,
    feed_priority: int,
) -> List[NewsItem]:
    """Parse RSS 2.0 or Atom XML bytes into a list of NewsItem objects."""
    root = ET.fromstring(xml_bytes)
    items: List[NewsItem] = []

    # RSS 2.0 <item> elements
    rss_items = [el for el in root.iter() if el.tag.split("}", 1)[-1].lower() == "item"]
    if rss_items:
        for el in rss_items:
            title = truncate_headline(clean_text(_find_child_text(el, ("title",))))
            link = _find_child_text(el, ("link", "guid"))
            pub_raw = _find_child_text(el, ("pubdate", "date", "published", "updated"))
            pub_dt = parse_datetime(pub_raw)
            if not title or not link or not link.startswith(("http://", "https://")) or pub_dt is None:
                continue
            items.append(
                NewsItem(
                    title=title,
                    url=link,
                    source=source,
                    default_tag=short_tag,
                    published_at=pub_dt,
                    feed_priority=feed_priority,
                )
            )
        return items

    # Atom <entry> elements
    atom_entries = [el for el in root.iter() if el.tag.split("}", 1)[-1].lower() == "entry"]
    for el in atom_entries:
        title = truncate_headline(clean_text(_find_child_text(el, ("title",))))
        link = _find_atom_link(el)
        pub_raw = _find_child_text(el, ("published", "updated"))
        pub_dt = parse_datetime(pub_raw)
        if not title or not link or not link.startswith(("http://", "https://")) or pub_dt is None:
            continue
        items.append(
            NewsItem(
                title=title,
                url=link,
                source=source,
                default_tag=short_tag,
                published_at=pub_dt,
                feed_priority=feed_priority,
            )
        )
    return items


def fetch_feed(
    feed: Dict[str, str],
    feed_priority: int,
    ssl_context: ssl.SSLContext,
    timeout: int = 12,
) -> List[NewsItem]:
    """Download and parse a single RSS/Atom feed, returning [] on error."""
    source = feed["source"]
    url = feed["url"]
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml;q=0.9, */*;q=0.1",
        },
    )
    try:
        with urllib.request.urlopen(req, context=ssl_context, timeout=timeout) as resp:
            content_type = (resp.headers.get("Content-Type") or "").lower()
            raw_bytes = resp.read()
            if "text/html" in content_type and b"<rss" not in raw_bytes[:500].lower() and b"<feed" not in raw_bytes[:500].lower():
                logger.warning("Skipping %s: received HTML instead of RSS/XML (possibly blocked/redirected).", source)
                return []
            items = parse_feed_xml(raw_bytes, source, feed["short_tag"], feed_priority)
            logger.info("Fetched %d items from %s.", len(items), source)
            return items
    except (urllib.error.URLError, TimeoutError, ET.ParseError, OSError) as exc:
        logger.warning("Failed to fetch %s (%s): %s", source, url, exc)
        return []


def deduplicate_items(items: Sequence[NewsItem]) -> List[NewsItem]:
    """Remove exact URL duplicates and near-duplicate headlines, keeping newest/highest-priority."""
    # Sort newest first, then by feed priority
    ordered = sorted(items, key=lambda x: (-x.published_at.timestamp(), x.feed_priority))
    unique: List[NewsItem] = []
    seen_urls: set[str] = set()

    for item in ordered:
        canon_url = canonicalize_url(item.url)
        if canon_url in seen_urls:
            continue
        if any(is_similar_title(item.title, existing.title) for existing in unique):
            continue
        seen_urls.add(canon_url)
        unique.append(item)
    return unique


def select_top_items(
    items: Sequence[NewsItem],
    now: datetime,
    window_hours: int,
    min_items: int,
    max_items: int,
) -> Tuple[List[NewsItem], int]:
    """
    Filter items to the requested lookback window (default 24h) and select up to `max_items`
    while balancing sources when multiple outlets are available.
    Automatically widens the window (48h -> 72h -> 168h) if too few articles exist.
    """
    deduped = deduplicate_items(items)
    if not deduped:
        return [], window_hours

    candidate_windows = [window_hours]
    for fallback_h in (48, 72, 168):
        if fallback_h > window_hours:
            candidate_windows.append(fallback_h)

    selected_pool: List[NewsItem] = []
    used_window = window_hours

    for hours in candidate_windows:
        cutoff = now - timedelta(hours=hours)
        pool = [item for item in deduped if item.published_at >= cutoff]
        used_window = hours
        selected_pool = pool
        if len(pool) >= min_items:
            break

    # If still fewer than min_items, fall back to the freshest items available
    if len(selected_pool) < min_items:
        selected_pool = list(deduped[:max_items])

    # Balance across sources when >= 2 sources have articles (cap per source, then fill remainder)
    distinct_sources = {item.source for item in selected_pool}
    if len(distinct_sources) >= 2:
        per_source_cap = max(2, (max_items + len(distinct_sources) - 1) // len(distinct_sources) + 1)
        chosen: List[NewsItem] = []
        counts: Dict[str, int] = {}
        overflow: List[NewsItem] = []

        for item in selected_pool:
            if len(chosen) >= max_items:
                break
            if counts.get(item.source, 0) < per_source_cap:
                chosen.append(item)
                counts[item.source] = counts.get(item.source, 0) + 1
            else:
                overflow.append(item)

        if len(chosen) < max_items:
            chosen.extend(overflow[: max_items - len(chosen)])
        chosen.sort(key=lambda x: -x.published_at.timestamp())
        return chosen, used_window

    return selected_pool[:max_items], used_window


def build_payload(
    items: Sequence[NewsItem],
    now: datetime,
    used_window_hours: int,
    active_sources: Sequence[str],
) -> Dict[str, object]:
    """Construct the JSON structure consumed by `_layouts/default.html`."""
    return {
        "updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_hours": used_window_hours,
        "language": "en",
        "sources": list(active_sources),
        "labels": {
            "he": "מבזקים",
            "en": "NEWS",
        },
        "items": [
            {
                "tag": item.tag,
                "text": item.title,
                "url": item.url,
                "source": item.source,
                "published_at": item.published_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
            for item in items
        ],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch daily women's football news for the site banner.")
    parser.add_argument("--hours", type=int, default=24, help="Primary lookback window in hours (default: 24)")
    parser.add_argument("--min-items", type=int, default=5, help="Minimum items before widening lookback window (default: 5)")
    parser.add_argument("--max-items", type=int, default=8, help="Maximum items to include in the banner (default: 8)")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH, help="Output JSON path")
    parser.add_argument("--dry-run", action="store_true", help="Print resulting JSON without writing to disk")
    args = parser.parse_args(argv)

    now = datetime.now(timezone.utc)
    ssl_ctx = build_ssl_context()

    all_items: List[NewsItem] = []
    active_sources: List[str] = []

    for idx, feed in enumerate(RSS_FEEDS):
        feed_items = fetch_feed(feed, feed_priority=idx, ssl_context=ssl_ctx)
        if feed_items:
            all_items.extend(feed_items)
            active_sources.append(feed["source"])

    if not all_items:
        logger.error("No items retrieved from any RSS feed. Keeping existing %s untouched.", args.output)
        return 1

    selected, used_window = select_top_items(
        all_items,
        now=now,
        window_hours=args.hours,
        min_items=args.min_items,
        max_items=args.max_items,
    )

    payload = build_payload(selected, now=now, used_window_hours=used_window, active_sources=active_sources)
    rendered = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"

    if args.dry_run:
        print(rendered)
        return 0

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered, encoding="utf-8")
    logger.info(
        "Wrote %d news items (window=%dh, sources=%s) to %s",
        len(selected),
        used_window,
        ", ".join(active_sources),
        args.output,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
