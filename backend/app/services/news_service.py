import httpx
import feedparser
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

from app.cache import cache
from app.models.schemas import NewsItem, NewsResponse

FEEDS = {
    "local": [
        ("Gothamist", "https://gothamist.com/feed"),
        ("NYC Patch", "https://patch.com/new-york/new-york-city/rss"),
    ],
    "national": [
        ("Google News US", "https://news.google.com/rss?hl=en-US&gl=US&ceid=US:en"),
        ("AP News", "https://news.google.com/rss/search?q=site:apnews.com&hl=en-US&gl=US"),
    ],
    "global": [
        ("Google News World", "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx1YlY4U0FtVnVHZ0pWVXlnQVAB?hl=en-US&gl=US"),
        ("Reuters World", "https://news.google.com/rss/search?q=site:reuters.com+world&hl=en-US&gl=US"),
    ],
    "tech": [
        ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index"),
        ("Hacker News", "https://hnrss.org/frontpage"),
        ("Google News Tech", "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGRqTVhZU0FtVnVHZ0pWVXlnQVAB?hl=en-US&gl=US"),
    ],
}


def _parse_date(entry) -> str:
    for attr in ("published", "updated"):
        val = getattr(entry, attr, None) or entry.get(attr)
        if val:
            try:
                return parsedate_to_datetime(val).isoformat()
            except Exception:
                return val
    return datetime.now(timezone.utc).isoformat()


def _get_image(entry) -> str:
    for link in getattr(entry, "links", []):
        if link.get("type", "").startswith("image"):
            return link.get("href", "")
    if hasattr(entry, "media_content"):
        for m in entry.media_content:
            if m.get("medium") == "image" or m.get("url", "").endswith((".jpg", ".png")):
                return m.get("url", "")
    enclosures = getattr(entry, "enclosures", [])
    for enc in enclosures:
        if enc.get("type", "").startswith("image"):
            return enc.get("href", enc.get("url", ""))
    return ""


async def _fetch_feed(name: str, url: str, category: str) -> list[NewsItem]:
    items = []
    try:
        async with httpx.AsyncClient(timeout=15, follow_redirects=True) as client:
            resp = await client.get(url, headers={"User-Agent": "HomebaseDashboard/1.0"})
            resp.raise_for_status()
        feed = feedparser.parse(resp.text)
        for entry in feed.entries[:15]:
            items.append(NewsItem(
                title=entry.get("title", "No title"),
                url=entry.get("link", ""),
                source=name,
                published=_parse_date(entry),
                summary=entry.get("summary", "")[:300],
                image_url=_get_image(entry),
                category=category,
            ))
    except Exception:
        pass
    return items


async def fetch_news(category: str = "national") -> NewsResponse:
    cache_key = f"news_{category}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    feeds = FEEDS.get(category, FEEDS["national"])
    all_items: list[NewsItem] = []
    for name, url in feeds:
        items = await _fetch_feed(name, url, category)
        all_items.extend(items)

    all_items.sort(key=lambda x: x.published, reverse=True)

    result = NewsResponse(
        category=category,
        items=all_items[:30],
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    cache.set(cache_key, result, ttl_seconds=600)
    return result


async def search_news(query: str) -> list[NewsItem]:
    cache_key = f"news_search_{query}"
    cached = cache.get(cache_key)
    if cached:
        return cached

    url = f"https://news.google.com/rss/search?q={query}&hl=en-US&gl=US"
    items = await _fetch_feed("Google News", url, "search")
    cache.set(cache_key, items, ttl_seconds=600)
    return items
