import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sse_starlette.sse import EventSourceResponse

from app.database import init_db
from app.routers import weather, news, finance, unrest, cameras, settings
from app.services.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    start_scheduler()
    logger.info("Homebase Dashboard backend started")
    yield
    stop_scheduler()
    logger.info("Homebase Dashboard backend stopped")


app = FastAPI(
    title="Homebase Dashboard API",
    description="Aggregated dashboard for weather, news, finance, and unrest monitoring",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(weather.router)
app.include_router(news.router)
app.include_router(finance.router)
app.include_router(unrest.router)
app.include_router(cameras.router)
app.include_router(settings.router)


@app.get("/api/health")
async def health():
    return {"status": "ok", "timestamp": datetime.now(timezone.utc).isoformat()}


@app.get("/api/stream")
async def stream():
    async def event_generator():
        while True:
            try:
                from app.services.unrest_service import fetch_unrest
                data = await fetch_unrest()
                yield {
                    "event": "unrest",
                    "data": json.dumps({
                        "severity_summary": data.severity_summary,
                        "event_count": len(data.events),
                        "updated_at": data.updated_at,
                    }),
                }
            except Exception as e:
                yield {
                    "event": "error",
                    "data": json.dumps({"error": str(e)}),
                }
            await asyncio.sleep(60)

    return EventSourceResponse(event_generator())
