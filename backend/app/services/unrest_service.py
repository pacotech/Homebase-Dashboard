import httpx
from datetime import datetime, timezone, timedelta

from app.cache import cache
from app.database import get_setting, get_unrest_keywords
from app.models.schemas import UnrestEvent, UnrestResponse, Camera
from app.services.camera_service import fetch_cameras, find_nearest_cameras


async def _fetch_gdelt_events(lat: float, lon: float) -> list[UnrestEvent]:
    events = []
    try:
        query = "protest OR riot OR unrest OR demonstration OR march"
        url = "https://api.gdeltproject.org/api/v2/doc/doc"
        params = {
            "query": f"{query} near:{lat},{lon}",
            "mode": "ArtList",
            "maxrecords": 30,
            "format": "json",
            "timespan": "7d",
        }
        async with httpx.AsyncClient(timeout=20) as client:
            resp = await client.get(url, params=params)
            if resp.status_code == 200:
                data = resp.json()
                articles = data.get("articles", [])
                for art in articles:
                    severity = _compute_severity(art.get("title", ""), art.get("tone", 0))
                    events.append(UnrestEvent(
                        title=art.get("title", "Unknown event"),
                        url=art.get("url", ""),
                        source="GDELT",
                        location=art.get("sourcecountry", "Unknown"),
                        latitude=lat,
                        longitude=lon,
                        event_type=_classify_event(art.get("title", "")),
                        severity=severity,
                        date=art.get("seendate", datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")),
                        keywords=_extract_keywords(art.get("title", "")),
                    ))
    except Exception:
        pass
    return events


def _compute_severity(title: str, tone: float = 0) -> int:
    title_lower = title.lower()
    score = 1
    high_severity = ["riot", "violence", "clash", "attack", "death", "kill", "shoot", "injur"]
    medium_severity = ["protest", "demonstration", "march", "rally", "strike", "unrest", "arrest"]

    for word in high_severity:
        if word in title_lower:
            score = max(score, 4)
    for word in medium_severity:
        if word in title_lower:
            score = max(score, 2)

    if isinstance(tone, (int, float)) and tone < -5:
        score = min(score + 1, 5)

    return score


def _classify_event(title: str) -> str:
    title_lower = title.lower()
    if any(w in title_lower for w in ["riot", "violence", "clash"]):
        return "riot"
    if any(w in title_lower for w in ["protest", "demonstration", "march", "rally"]):
        return "protest"
    if "strike" in title_lower:
        return "strike"
    return "unrest"


def _extract_keywords(title: str) -> list[str]:
    keywords = get_unrest_keywords()
    return [kw for kw in keywords if kw.lower() in title.lower()]


def _severity_summary(events: list[UnrestEvent]) -> str:
    if not events:
        return "No unrest events detected"
    max_sev = max(e.severity for e in events)
    count = len(events)
    if max_sev >= 4:
        return f"HIGH ALERT: {count} event(s) detected with high severity"
    if max_sev >= 3:
        return f"ELEVATED: {count} event(s) detected with moderate severity"
    if max_sev >= 2:
        return f"MONITOR: {count} event(s) detected, low-moderate severity"
    return f"LOW: {count} event(s) detected, low severity"


async def fetch_unrest() -> UnrestResponse:
    cached = cache.get("unrest")
    if cached:
        return cached

    lat = float(get_setting("latitude", "40.7128"))
    lon = float(get_setting("longitude", "-74.0060"))

    events = await _fetch_gdelt_events(lat, lon)

    all_cameras = await fetch_cameras()
    nearby = []
    if events:
        high_severity = [e for e in events if e.severity >= 3]
        if high_severity:
            for event in high_severity[:3]:
                if event.latitude and event.longitude:
                    nearby.extend(find_nearest_cameras(all_cameras, event.latitude, event.longitude, limit=2))
        if not nearby and all_cameras:
            nearby = all_cameras[:4]
    else:
        if all_cameras:
            nearby = all_cameras[:4]

    seen_ids = set()
    unique_cameras = []
    for cam in nearby:
        if cam.id not in seen_ids:
            seen_ids.add(cam.id)
            unique_cameras.append(cam)

    result = UnrestResponse(
        events=events,
        nearby_cameras=unique_cameras[:6],
        severity_summary=_severity_summary(events),
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    cache.set("unrest", result, ttl_seconds=600)
    return result
