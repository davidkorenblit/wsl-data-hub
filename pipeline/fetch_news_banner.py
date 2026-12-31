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
DEFAULT_WORLD_CUP_OUTPUT_PATH = PROJECT_ROOT / "_data" / "world_cup_news.json"
DEFAULT_TRANSFERS_OUTPUT_PATH = PROJECT_ROOT / "_data" / "transfers_news.json"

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
    {
        "source": "WSL Transfers Feed",
        "short_tag": "TRANSFERS",
        "url": "https://news.google.com/rss/search?q=(%22WSL%22+OR+%22Women%27s+Super+League%22+OR+%22Chelsea+Women%22+OR+%22Tottenham+Women%22+OR+%22Arsenal+Women%22)+(sign+OR+signs+OR+signing+OR+transfer+OR+loan+OR+joins)+-%22Premier+League%22+-EFL+-%22League+One%22+when:7d&hl=en-GB&gl=GB&ceid=GB:en",
        "transfers_only": "1",
    },
    {
        "source": "Global Transfers Feed",
        "short_tag": "TRANSFERS",
        "url": "https://news.google.com/rss/search?q=(%22NWSL%22+OR+%22Liga+F%22+OR+%22Barcelona+Femeni%22+OR+%22Lyon+Women%22+OR+%22OL+Lyonnes%22+OR+%22Bayern+Munich+Women%22)+(sign+OR+signs+OR+signing+OR+transfer+OR+loan+OR+joins)+when:7d&hl=en-US&gl=US&ceid=US:en",
        "transfers_only": "1",
    },
]

# Transfer & rumour detection patterns (used for daily Transfers & Rumours digest)
TRANSFER_OFFICIAL_RE = re.compile(
    r"\b(?:sign(?:s|ed|ing)?(?!\s+off\b)|join(?:s|ed|ing)?|rejoin(?:s|ed|ing)?|complete(?:s|d)?\s+(?:move|signing|deal|transfer)|"
    r"announce(?:s|d)?\s+(?:signing|arrival|transfer)|loan(?:ed|s)?\s+(?:to|from|move|deal)|"
    r"new\s+(?:contract|deal)|contract\s+extension|extend(?:s|ed)?\s+(?:contract|deal|stay)|"
    r"re-?sign(?:s|ed)?|permanent\s+(?:move|deal|transfer)|departs|leaves\s+(?:club|chelsea|arsenal|spurs|united|city|brighton|everton|liverpool|villa|west\s+ham|leicester|palace|birmingham|charlton)|"
    r"agrees?\s+(?:to\s+join|deal|terms))\b",
    flags=re.IGNORECASE,
)
TRANSFER_RUMOUR_RE = re.compile(
    r"\b(?:rumour|rumor|linked\s+with|target(?:s|ing)?|bid(?:s|ding)?|interest(?:ed)?\s+in|"
    r"in\s+talks|talks\s+(?:to|over|with)|eye(?:s|ing)?|chas(?:e|ing)|close\s+to\s+(?:signing|deal|move)|"
    r"set\s+to\s+(?:sign|join)|poised\s+to|nearing|pre-?contract|free\s+agent|transfer\s+(?:window|news|roundup|gossip|tracker|latest))\b",
    flags=re.IGNORECASE,
)
TRANSFER_EXCLUDE_RE = re.compile(
    r"\b(?:podcast|women'?s\s+football\s+weekly|highlights|all\s+the\s+goals|match\s+report|talking\s+points|"
    r"power\s+rankings|schedule|camp\s+roster|sign\s+off|rhinos|rugby|warriors|st\s+helens|hull\s+kr|hull\s+fc|"
    r"premier\s+league|efl|league\s+one|league\s+two|derby\s+county|portsmouth|oxford\s+united|millwall|"
    r"preston\s+north\s+end|blackburn\s+rovers|middlesbrough|sheffield\s+wednesday|plymouth\s+argyle|"
    r"coventry\s+city|hull\s+city|cardiff\s+city|swansea\s+city|bristol\s+rovers|bolton\s+wanderers|"
    r"barnsley|wigan\s+athletic|qpr|men'?s\s+team)\b",
    flags=re.IGNORECASE,
)

# Curated women's football podcast RSS feeds for the World Cup Hub
PODCAST_FEEDS: List[Dict[str, str]] = [
    {
        "source": "BBC Women's Football Weekly",
        "short_tag": "BBC PODCAST",
        "host": "Ben Haines & Ellen White",
        "url": "https://podcasts.files.bbci.co.uk/p0bynvcn.rss",
        "show_url": "https://www.bbc.co.uk/programmes/p0bynvcn",
    },
    {
        "source": "The Women's Game",
        "short_tag": "THE WOMEN'S GAME",
        "host": "Sam Mewis (Men in Blazers)",
        "url": "https://rss.art19.com/the-womens-game",
        "show_url": "https://podcasts.apple.com/us/podcast/the-womens-game/id1733926389",
    },
    {
        "source": "The Guardian Women's Football Weekly",
        "short_tag": "GUARDIAN POD",
        "host": "Faye Carruthers & Suzy Wrack",
        "url": "https://www.theguardian.com/football/series/theguardianswomensfootballweekly/podcast.xml",
        "show_url": "https://www.theguardian.com/football/series/theguardianswomensfootballweekly",
    },
    {
        "source": "Full Time (The Athletic)",
        "short_tag": "FULL TIME",
        "host": "The Athletic Women's Soccer",
        "url": "https://feeds.acast.com/public/shows/6818801871c041c8cc75b143",
        "show_url": "https://shows.acast.com/6818801871c041c8cc75b143",
    },
]

# World Cup 2027 relevance patterns: primary (explicit tournament/draw) and secondary (international football)
WC_PRIMARY_RE = re.compile(
    r"\b(?:world\s*cup|wwc|brazil\s*2027|brasil\s*2027|2027\s*draw|world\s*cup\s*draw|"
    r"group\s*[a-h]\b.*(?:world\s*cup|brazil|2027)|inter-?confederation\s*play-?off|"
    r"fifa\s*women|maracan[aã])\b",
    flags=re.IGNORECASE,
)
WC_SECONDARY_RE = re.compile(
    r"\b(?:lionesses|uswnt|matildas|nadeshiko|la\s*roja|sele[cç][aã]o|marta|"
    r"world\s*cup\s*qualif|play-?offs?|international\s*break|national\s*team|"
    r"england\s*women|brazil\s*women|spain\s*women|france\s*women|germany\s*women|"
    r"japan\s*women|australia\s*women|sarina\s*wiegman|emma\s*hayes)\b",
    flags=re.IGNORECASE,
)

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
    description: str = ""
    duration: str = ""
    kind: str = "article"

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


def _find_enclosure_url(elem: ET.Element) -> str:
    """Extract media enclosure URL (common in podcast RSS items)."""
    for child in elem:
        local = child.tag.split("}", 1)[-1].lower()
        if local == "enclosure":
            url = (child.attrib.get("url") or "").strip()
            if url.startswith(("http://", "https://")):
                return url
    return ""


def format_duration(raw: str) -> str:
    """Normalize itunes:duration (seconds or HH:MM:SS) to a compact readable label."""
    value = (raw or "").strip()
    if not value:
        return ""
    if value.isdigit():
        total_sec = int(value)
        mins = max(1, round(total_sec / 60))
        if mins >= 60:
            return f"{mins // 60}h {mins % 60:02d}m"
        return f"{mins} min"
    parts = [p for p in value.split(":") if p.isdigit()]
    if len(parts) == 3:
        h, m = int(parts[0]), int(parts[1])
        return f"{h}h {m:02d}m" if h > 0 else f"{m} min"
    if len(parts) == 2:
        return f"{int(parts[0])} min"
    return value[:16]


def parse_feed_xml(
    xml_bytes: bytes,
    source: str,
    short_tag: str,
    feed_priority: int,
    kind: str = "article",
    fallback_url: str = "",
) -> List[NewsItem]:
    """Parse RSS 2.0 or Atom XML bytes into a list of NewsItem objects."""
    root = ET.fromstring(xml_bytes)
    items: List[NewsItem] = []

    # RSS 2.0 <item> elements
    rss_items = [el for el in root.iter() if el.tag.split("}", 1)[-1].lower() == "item"]
    if rss_items:
        for el in rss_items:
            title = truncate_headline(clean_text(_find_child_text(el, ("title",))))
            # Always prefer explicit <link> over <guid> (Acast/BBC often put non-URL <guid> first)
            link = _find_child_text(el, ("link",))
            if not link.startswith(("http://", "https://")):
                guid_link = _find_child_text(el, ("guid",))
                if guid_link.startswith(("http://", "https://")):
                    link = guid_link
            if not link.startswith(("http://", "https://")):
                # For podcasts, prefer the verified web show page over raw .mp3 CDN enclosures
                link = fallback_url if (kind == "podcast" and fallback_url) else (_find_enclosure_url(el) or fallback_url)
            pub_raw = _find_child_text(el, ("pubdate", "date", "published", "updated"))
            pub_dt = parse_datetime(pub_raw)
            if not title or not link or not link.startswith(("http://", "https://")) or pub_dt is None:
                continue
            desc = truncate_headline(
                clean_text(_find_child_text(el, ("description", "summary", "subtitle"))),
                max_len=190,
            )
            dur = format_duration(_find_child_text(el, ("duration",))) if kind == "podcast" else ""
            items.append(
                NewsItem(
                    title=title,
                    url=link,
                    source=source,
                    default_tag=short_tag,
                    published_at=pub_dt,
                    feed_priority=feed_priority,
                    description=desc,
                    duration=dur,
                    kind=kind,
                )
            )
        return items

    # Atom <entry> elements
    atom_entries = [el for el in root.iter() if el.tag.split("}", 1)[-1].lower() == "entry"]
    for el in atom_entries:
        title = truncate_headline(clean_text(_find_child_text(el, ("title",))))
        link = _find_atom_link(el) or fallback_url
        pub_raw = _find_child_text(el, ("published", "updated"))
        pub_dt = parse_datetime(pub_raw)
        if not title or not link or not link.startswith(("http://", "https://")) or pub_dt is None:
            continue
        desc = truncate_headline(
            clean_text(_find_child_text(el, ("summary", "content"))),
            max_len=190,
        )
        items.append(
            NewsItem(
                title=title,
                url=link,
                source=source,
                default_tag=short_tag,
                published_at=pub_dt,
                feed_priority=feed_priority,
                description=desc,
                kind=kind,
            )
        )
    return items


def fetch_feed(
    feed: Dict[str, str],
    feed_priority: int,
    ssl_context: ssl.SSLContext,
    timeout: int = 12,
    kind: str = "article",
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
            items = parse_feed_xml(
                raw_bytes,
                source,
                feed["short_tag"],
                feed_priority,
                kind=kind,
                fallback_url=feed.get("show_url", ""),
            )
            logger.info("Fetched %d %s items from %s.", len(items), kind, source)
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
        if item.kind != "podcast" and canon_url in seen_urls:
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


def world_cup_relevance(item: NewsItem) -> int:
    """Return 2 for explicit World Cup 2027/draw mentions, 1 for international football, 0 otherwise."""
    blob = f"{item.title} {item.description}"
    if WC_PRIMARY_RE.search(blob):
        return 2
    if WC_SECONDARY_RE.search(blob):
        return 1
    return 0


def select_world_cup_items(
    items: Sequence[NewsItem],
    now: datetime,
    window_days: int = 14,
    max_items: int = 8,
    pad_with_latest: bool = False,
) -> Tuple[List[Tuple[NewsItem, int]], int]:
    """
    Filter items relevant to FIFA Women's World Cup 2027 within `window_days`
    (widening to 30 days if fewer than 3 matches exist).
    Optionally pads with freshest general items (e.g. latest podcast episodes).
    """
    deduped = deduplicate_items(items)
    if not deduped:
        return [], window_days

    scored = [(item, world_cup_relevance(item)) for item in deduped]
    relevant = [(item, score) for item, score in scored if score > 0]

    used_days = window_days
    pool: List[Tuple[NewsItem, int]] = []
    for days in (window_days, max(window_days, 30)):
        cutoff = now - timedelta(days=days)
        candidate = [(item, score) for item, score in relevant if item.published_at >= cutoff]
        used_days = days
        pool = candidate
        if len(pool) >= 3:
            break

    # Sort primarily by World Cup relevance (explicit WWC first), then newest first
    pool.sort(key=lambda pair: (-pair[1], -pair[0].published_at.timestamp(), pair[0].feed_priority))
    selected = pool[:max_items]

    if pad_with_latest and len(selected) < min(4, max_items):
        chosen_urls = {canonicalize_url(item.url) for item, _ in selected}
        cutoff = now - timedelta(days=used_days)
        for item, score in scored:
            if len(selected) >= min(4, max_items):
                break
            if item.published_at < cutoff:
                continue
            c_url = canonicalize_url(item.url)
            if c_url not in chosen_urls:
                selected.append((item, score))
                chosen_urls.add(c_url)

    return selected, used_days


def build_world_cup_payload(
    news_pairs: Sequence[Tuple[NewsItem, int]],
    podcast_pairs: Sequence[Tuple[NewsItem, int]],
    now: datetime,
    window_days: int,
    active_news_sources: Sequence[str],
    active_podcast_sources: Sequence[str],
) -> Dict[str, object]:
    """Construct `_data/world_cup_news.json` consumed by `_includes/world_cup_page.html`."""
    return {
        "updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_days": window_days,
        "news_sources": list(active_news_sources),
        "podcast_sources": list(active_podcast_sources),
        "featured_shows": [
            {
                "name": p["source"],
                "host": p["host"],
                "tag": p["short_tag"],
                "url": p["show_url"],
            }
            for p in PODCAST_FEEDS
        ],
        "news": [
            {
                "tag": "WORLD CUP" if score == 2 else item.tag,
                "title": item.title,
                "summary": item.description,
                "url": item.url,
                "source": item.source,
                "published_at": item.published_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "date": item.published_at.strftime("%Y-%m-%d"),
                "relevance": "world_cup" if score == 2 else "international",
            }
            for item, score in news_pairs
        ],
        "podcasts": [
            {
                "tag": "WORLD CUP" if score == 2 else ("INTL" if score == 1 else item.default_tag),
                "title": item.title,
                "summary": item.description,
                "url": item.url,
                "source": item.source,
                "duration": item.duration,
                "published_at": item.published_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "date": item.published_at.strftime("%Y-%m-%d"),
                "relevance": "world_cup" if score == 2 else ("international" if score == 1 else "general"),
            }
            for item, score in podcast_pairs
        ],
    }


def classify_transfer_item(item: NewsItem) -> Optional[str]:
    """Classify an article as 'official', 'rumour', or None if not transfer-related."""
    if "/audio/" in item.url or "/videos/" in item.url:
        return None
    if TRANSFER_EXCLUDE_RE.search(item.title):
        return None
    # Match primarily against the headline so general match reports aren't false positives
    has_rumour = bool(TRANSFER_RUMOUR_RE.search(item.title))
    has_official = bool(TRANSFER_OFFICIAL_RE.search(item.title))
    if not has_official and not has_rumour:
        return None
    if has_rumour and not re.search(r"\b(?:signs|signed|joins|joined|rejoins|completes|announced|extends|re-signs|leaves|departs)\b", item.title, flags=re.IGNORECASE):
        return "rumour"
    return "official" if has_official else "rumour"


def _strip_outlet_suffix(title: str) -> str:
    """Remove trailing ' - Outlet Name' added by Google News RSS."""
    return re.sub(r"\s+[-–—]\s+[^-–—]{2,40}$", "", title).strip()


def _is_duplicate_transfer(a: NewsItem, b: NewsItem) -> bool:
    """Stricter deduplication for transfer headlines (collapses multi-outlet coverage of same signing)."""
    ta = _strip_outlet_suffix(a.title)
    tb = _strip_outlet_suffix(b.title)
    if is_similar_title(ta, tb, threshold=0.34):
        return True
    tok_a = title_tokens(ta) - {"transfer", "deal", "move", "permanent", "return", "returns", "club", "wsl", "super", "league"}
    tok_b = title_tokens(tb) - {"transfer", "deal", "move", "permanent", "return", "returns", "club", "wsl", "super", "league"}
    shared = tok_a & tok_b
    # Same club tag + 2 shared proper/content words (e.g. "kerr" + "chelsea" or "sam" + "kerr") => same story
    if a.tag == b.tag and len(shared) >= 2:
        return True
    if len(shared) >= 3:
        return True
    return False


def select_transfer_items(
    items: List[NewsItem],
    now: datetime,
    window_days: int = 10,
    max_items: int = 10,
) -> Tuple[List[Tuple[NewsItem, str]], int]:
    """Select deduplicated transfer signings and rumours within the lookback window."""
    cutoff = now - timedelta(days=window_days)
    recent = [i for i in items if i.published_at >= cutoff]
    # Prefer primary outlets (BBC, Guardian, SheKicks, Equalizer) over Google News aggregator on same day
    recent.sort(key=lambda i: (i.feed_priority >= 5, -i.published_at.timestamp(), i.feed_priority))

    seen_urls: set[str] = set()
    selected: List[Tuple[NewsItem, str]] = []

    for item in recent:
        status = classify_transfer_item(item)
        if not status:
            continue
        norm_url = canonicalize_url(item.url)
        if norm_url in seen_urls:
            continue
        if any(_is_duplicate_transfer(item, existing) for existing, _ in selected):
            continue
        seen_urls.add(norm_url)
        selected.append((item, status))
        if len(selected) >= max_items:
            break

    # Final chronological sort (newest first)
    selected.sort(key=lambda pair: -pair[0].published_at.timestamp())
    return selected, window_days


def build_transfers_payload(
    pairs: List[Tuple[NewsItem, str]],
    now: datetime,
    window_days: int,
    active_sources: List[str],
) -> Dict[str, object]:
    """Build `_data/transfers_news.json` payload for the daily Transfers & Rumours strip."""
    return {
        "updated_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "window_days": window_days,
        "sources": active_sources,
        "labels": {
            "he": "העברות ושמועות",
            "en": "TRANSFERS",
        },
        "items": [
            {
                "tag": item.tag,
                "status": status,
                "status_he": "רשמי" if status == "official" else "שמועה",
                "status_en": "OFFICIAL" if status == "official" else "RUMOUR",
                "text": item.title,
                "url": item.url,
                "source": item.source,
                "published_at": item.published_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "date": item.published_at.strftime("%Y-%m-%d"),
            }
            for item, status in pairs
        ],
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Fetch daily women's football news for the site banner.")
    parser.add_argument("--hours", type=int, default=24, help="Primary lookback window in hours (default: 24)")
    parser.add_argument("--min-items", type=int, default=5, help="Minimum items before widening lookback window (default: 5)")
    parser.add_argument("--max-items", type=int, default=8, help="Maximum items to include in the banner (default: 8)")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT_PATH, help="Output JSON path")
    parser.add_argument(
        "--world-cup-output",
        type=Path,
        default=None,
        help="Optional output JSON path for World Cup 2027 news & podcasts (e.g. _data/world_cup_news.json)",
    )
    parser.add_argument("--wc-days", type=int, default=14, help="Lookback window in days for World Cup feed (default: 14)")
    parser.add_argument(
        "--transfers-output",
        type=Path,
        default=None,
        help="Optional output JSON path for daily WSL transfers & rumours (e.g. _data/transfers_news.json)",
    )
    parser.add_argument("--transfers-days", type=int, default=10, help="Lookback window in days for Transfers feed (default: 10)")
    parser.add_argument("--dry-run", action="store_true", help="Print resulting JSON without writing to disk")
    args = parser.parse_args(argv)

    now = datetime.now(timezone.utc)
    ssl_ctx = build_ssl_context()

    all_items: List[NewsItem] = []
    transfer_pool_items: List[NewsItem] = []
    active_sources: List[str] = []

    for idx, feed in enumerate(RSS_FEEDS):
        feed_items = fetch_feed(feed, feed_priority=idx, ssl_context=ssl_ctx, kind="article")
        if feed_items:
            transfer_pool_items.extend(feed_items)
            if not feed.get("transfers_only"):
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
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
        logger.info(
            "Wrote %d news items (window=%dh, sources=%s) to %s",
            len(selected),
            used_window,
            ", ".join(active_sources),
            args.output,
        )

    # Optional World Cup 2027 News & Podcasts digest
    if args.world_cup_output is not None:
        all_podcasts: List[NewsItem] = []
        active_podcast_sources: List[str] = []
        for idx, pfeed in enumerate(PODCAST_FEEDS):
            p_items = fetch_feed(pfeed, feed_priority=idx, ssl_context=ssl_ctx, kind="podcast")
            if p_items:
                all_podcasts.extend(p_items)
                active_podcast_sources.append(pfeed["source"])

        wc_news, wc_news_days = select_world_cup_items(
            all_items, now=now, window_days=args.wc_days, max_items=8, pad_with_latest=False
        )
        wc_pods, wc_pod_days = select_world_cup_items(
            all_podcasts, now=now, window_days=args.wc_days, max_items=6, pad_with_latest=True
        )
        wc_payload = build_world_cup_payload(
            news_pairs=wc_news,
            podcast_pairs=wc_pods,
            now=now,
            window_days=max(wc_news_days, wc_pod_days),
            active_news_sources=active_sources,
            active_podcast_sources=active_podcast_sources,
        )
        wc_rendered = json.dumps(wc_payload, ensure_ascii=False, indent=2) + "\n"
        if args.dry_run:
            print(wc_rendered)
        else:
            args.world_cup_output.parent.mkdir(parents=True, exist_ok=True)
            args.world_cup_output.write_text(wc_rendered, encoding="utf-8")
            logger.info(
                "Wrote World Cup digest (%d news, %d podcasts) to %s",
                len(wc_news),
                len(wc_pods),
                args.world_cup_output,
            )

    # Optional Daily Transfers & Rumours digest
    if args.transfers_output is not None:
        tr_pairs, tr_days = select_transfer_items(
            transfer_pool_items,
            now=now,
            window_days=args.transfers_days,
            max_items=10,
        )
        tr_sources = list(dict.fromkeys([*active_sources, "WSL Transfers Feed", "Global Transfers Feed"]))
        tr_payload = build_transfers_payload(
            pairs=tr_pairs,
            now=now,
            window_days=tr_days,
            active_sources=tr_sources,
        )
        tr_rendered = json.dumps(tr_payload, ensure_ascii=False, indent=2) + "\n"
        if args.dry_run:
            print(tr_rendered)
        else:
            args.transfers_output.parent.mkdir(parents=True, exist_ok=True)
            args.transfers_output.write_text(tr_rendered, encoding="utf-8")
            logger.info(
                "Wrote %d transfer/rumour items (window=%dd) to %s",
                len(tr_pairs),
                tr_days,
                args.transfers_output,
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
