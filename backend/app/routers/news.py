from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import NewsResponse, NewsItem
from app.services.news_service import fetch_news, search_news

router = APIRouter(prefix="/api/news", tags=["news"])


@router.get("", response_model=NewsResponse)
async def get_news(category: str = Query("national", pattern="^(local|national|global|tech)$")):
    try:
        return await fetch_news(category)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"News fetch failed: {e}")


@router.get("/search", response_model=list[NewsItem])
async def search(q: str = Query(..., min_length=1)):
    try:
        return await search_news(q)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"News search failed: {e}")
