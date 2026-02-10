from fastapi import APIRouter, HTTPException

from app.models.schemas import FinanceResponse
from app.services.finance_service import fetch_finance
from app.database import add_ticker, remove_ticker, get_tickers

router = APIRouter(prefix="/api/finance", tags=["finance"])


@router.get("", response_model=FinanceResponse)
async def get_finance():
    try:
        return await fetch_finance()
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Finance fetch failed: {e}")


@router.get("/tickers")
async def list_tickers():
    return {"tickers": get_tickers()}


@router.post("/tickers/{symbol}")
async def add_ticker_endpoint(symbol: str):
    add_ticker(symbol.upper())
    return {"status": "added", "symbol": symbol.upper()}


@router.delete("/tickers/{symbol}")
async def remove_ticker_endpoint(symbol: str):
    remove_ticker(symbol.upper())
    return {"status": "removed", "symbol": symbol.upper()}
