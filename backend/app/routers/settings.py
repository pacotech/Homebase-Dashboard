from fastapi import APIRouter

from app.models.schemas import SettingsResponse, SettingsUpdate
from app.database import (
    get_all_settings,
    set_setting,
    get_tickers,
    add_ticker,
    remove_ticker,
    get_unrest_keywords,
    add_unrest_keyword,
    remove_unrest_keyword,
)
from app.cache import cache

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("", response_model=SettingsResponse)
async def get_settings():
    s = get_all_settings()
    return SettingsResponse(
        location_name=s.get("location_name", "New York City"),
        latitude=float(s.get("latitude", "40.7128")),
        longitude=float(s.get("longitude", "-74.0060")),
        theme=s.get("theme", "dark"),
        tickers=get_tickers(),
        unrest_keywords=get_unrest_keywords(),
        weather_refresh=int(s.get("weather_refresh", "15")),
        news_refresh=int(s.get("news_refresh", "10")),
        finance_refresh=int(s.get("finance_refresh", "5")),
        unrest_refresh=int(s.get("unrest_refresh", "10")),
    )


@router.put("")
async def update_settings(update: SettingsUpdate):
    if update.location_name is not None:
        set_setting("location_name", update.location_name)
    if update.latitude is not None:
        set_setting("latitude", str(update.latitude))
    if update.longitude is not None:
        set_setting("longitude", str(update.longitude))
    if update.theme is not None:
        set_setting("theme", update.theme)
    if update.weather_refresh is not None:
        set_setting("weather_refresh", str(update.weather_refresh))
    if update.news_refresh is not None:
        set_setting("news_refresh", str(update.news_refresh))
    if update.finance_refresh is not None:
        set_setting("finance_refresh", str(update.finance_refresh))
    if update.unrest_refresh is not None:
        set_setting("unrest_refresh", str(update.unrest_refresh))

    if update.tickers is not None:
        current = get_tickers()
        for t in current:
            if t not in update.tickers:
                remove_ticker(t)
        for t in update.tickers:
            add_ticker(t)

    if update.unrest_keywords is not None:
        current = get_unrest_keywords()
        for kw in current:
            if kw not in update.unrest_keywords:
                remove_unrest_keyword(kw)
        for kw in update.unrest_keywords:
            add_unrest_keyword(kw)

    # Clear caches so new settings take effect
    cache.clear()

    return {"status": "updated"}
