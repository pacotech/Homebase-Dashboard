from fastapi import APIRouter, HTTPException

from app.models.schemas import UnrestResponse
from app.services.unrest_service import fetch_unrest

router = APIRouter(prefix="/api/unrest", tags=["unrest"])


@router.get("", response_model=UnrestResponse)
async def get_unrest():
    try:
        return await fetch_unrest()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Unrest fetch failed: {e}")
