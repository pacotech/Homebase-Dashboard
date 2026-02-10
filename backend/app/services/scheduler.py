import asyncio
import logging

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.cache import cache

logger = logging.getLogger(__name__)

scheduler = AsyncIOScheduler()


async def _refresh_weather():
    try:
        cache.delete("weather")
        from app.services.weather_service import fetch_weather
        await fetch_weather()
        logger.info("Weather cache refreshed")
    except Exception as e:
        logger.error(f"Weather refresh failed: {e}")


async def _refresh_news():
    try:
        for cat in ["local", "national", "global", "tech"]:
            cache.delete(f"news_{cat}")
        from app.services.news_service import fetch_news
        for cat in ["local", "national", "global", "tech"]:
            await fetch_news(cat)
        logger.info("News cache refreshed")
    except Exception as e:
        logger.error(f"News refresh failed: {e}")


async def _refresh_finance():
    try:
        cache.delete("finance")
        from app.services.finance_service import fetch_finance
        await fetch_finance()
        logger.info("Finance cache refreshed")
    except Exception as e:
        logger.error(f"Finance refresh failed: {e}")


async def _refresh_unrest():
    try:
        cache.delete("unrest")
        from app.services.unrest_service import fetch_unrest
        await fetch_unrest()
        logger.info("Unrest cache refreshed")
    except Exception as e:
        logger.error(f"Unrest refresh failed: {e}")


async def _refresh_cameras():
    try:
        cache.delete("cameras")
        from app.services.camera_service import fetch_cameras
        await fetch_cameras()
        logger.info("Cameras cache refreshed")
    except Exception as e:
        logger.error(f"Cameras refresh failed: {e}")


def start_scheduler():
    scheduler.add_job(_refresh_weather, "interval", minutes=15, id="weather")
    scheduler.add_job(_refresh_news, "interval", minutes=10, id="news")
    scheduler.add_job(_refresh_finance, "interval", minutes=5, id="finance")
    scheduler.add_job(_refresh_unrest, "interval", minutes=10, id="unrest")
    scheduler.add_job(_refresh_cameras, "interval", minutes=30, id="cameras")
    scheduler.start()
    logger.info("Scheduler started")


def stop_scheduler():
    scheduler.shutdown()
