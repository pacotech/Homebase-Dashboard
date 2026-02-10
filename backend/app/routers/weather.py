from fastapi import APIRouter, HTTPException

from app.models.schemas import WeatherResponse
from app.services.weather_service import fetch_weather

router = APIRouter(prefix="/api/weather", tags=["weather"])


@router.get("", response_model=WeatherResponse)
async def get_weather():
    try:
        return await fetch_weather()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Weather fetch failed: {e}")
