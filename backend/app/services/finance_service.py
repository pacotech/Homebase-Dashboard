import yfinance as yf
import httpx
from datetime import datetime, timezone

from app.cache import cache
from app.database import get_tickers
from app.models.schemas import FinanceResponse, NewsItem, StockQuote
from app.services.news_service import _fetch_feed


def _fetch_quotes_sync(symbols: list[str]) -> list[StockQuote]:
    quotes = []
    for symbol in symbols:
        try:
            ticker = yf.Ticker(symbol)
            info = ticker.fast_info
            price = info.last_price
            prev = info.previous_close
            change = price - prev
            pct = (change / prev * 100) if prev else 0
            quotes.append(StockQuote(
                symbol=symbol,
                name=symbol,
                price=round(price, 2),
                change=round(change, 2),
                change_percent=round(pct, 2),
                market_cap=_format_market_cap(info.market_cap) if hasattr(info, "market_cap") and info.market_cap else "",
            ))
        except Exception:
            quotes.append(StockQuote(
                symbol=symbol,
                name=symbol,
                price=0,
                change=0,
                change_percent=0,
            ))
    return quotes


def _format_market_cap(val) -> str:
    if not val:
        return ""
    if val >= 1e12:
        return f"${val/1e12:.1f}T"
    if val >= 1e9:
        return f"${val/1e9:.1f}B"
    if val >= 1e6:
        return f"${val/1e6:.1f}M"
    return f"${val:,.0f}"


async def fetch_finance() -> FinanceResponse:
    cached = cache.get("finance")
    if cached:
        return cached

    symbols = get_tickers()
    if not symbols:
        symbols = ["SPY", "QQQ", "AAPL"]

    import asyncio
    loop = asyncio.get_event_loop()
    quotes = await loop.run_in_executor(None, _fetch_quotes_sync, symbols)

    headlines = await _fetch_feed(
        "Google Finance",
        "https://news.google.com/rss/topics/CAAqJggKIiBDQkFTRWdvSUwyMHZNRGx6TVdZU0FtVnVHZ0pWVXlnQVAB?hl=en-US&gl=US",
        "finance",
    )

    result = FinanceResponse(
        quotes=quotes,
        headlines=headlines[:10],
        updated_at=datetime.now(timezone.utc).isoformat(),
    )
    cache.set("finance", result, ttl_seconds=300)
    return result
