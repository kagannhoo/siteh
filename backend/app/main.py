import logging
from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import analysis, soc, sources, threats
from app.config import get_settings
from app.db.database import init_db
from app.websocket.manager import ws_manager

logger = logging.getLogger(__name__)
scheduler = AsyncIOScheduler()


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    await init_db()
    logger.info("Database initialized")

    scheduler.add_job(
        sources.scheduled_collection,
        "interval",
        seconds=settings.collector_interval_seconds,
        id="collect_threats",
        replace_existing=True,
    )
    scheduler.start()
    logger.info("Scheduler started — interval %ds", settings.collector_interval_seconds)

    # İlk veri toplama
    await sources.scheduled_collection()

    yield

    scheduler.shutdown(wait=False)
    logger.info("Shutdown complete")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="SİTEH API",
        description="SİTEH — Siber İstihbarat Tehdit Haritası",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(threats.router, prefix="/api")
    app.include_router(analysis.router, prefix="/api")
    app.include_router(sources.router, prefix="/api")
    app.include_router(soc.router, prefix="/api")

    @app.get("/api/health")
    async def health():
        from app.services.redis_bus import get_soc_metrics
        metrics = await get_soc_metrics()
        return {
            "status": "ok",
            "service": "siteh",
            "mode": "global_soc",
            "redis": metrics.get("redis", False),
        }

    @app.websocket("/ws/threats")
    async def websocket_threats(websocket: WebSocket):
        await ws_manager.handle(websocket)

    return app


app = create_app()
