from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import Camera
from app.services.camera_service import fetch_cameras, find_nearest_cameras

router = APIRouter(prefix="/api/cameras", tags=["cameras"])


@router.get("", response_model=list[Camera])
async def get_cameras():
    try:
        return await fetch_cameras()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Camera fetch failed: {e}")


@router.get("/nearby", response_model=list[Camera])
async def get_nearby_cameras(
    lat: float = Query(...),
    lon: float = Query(...),
    limit: int = Query(3, ge=1, le=10),
):
    try:
        cameras = await fetch_cameras()
        return find_nearest_cameras(cameras, lat, lon, limit)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Camera fetch failed: {e}")
