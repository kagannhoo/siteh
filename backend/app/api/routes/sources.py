import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.collectors.abuseipdb import AbuseIPDBCollector, HoneypotCollector
from app.collectors.censys import CensysCollector
from app.collectors.pipeline import set_enrichment_ips
from app.collectors.shodan import ShodanCollector
from app.config import get_settings
from app.db.database import async_session, get_db
from app.models.schemas import SourceStatus
from app.websocket.manager import ws_manager

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/sources", tags=["sources"])

COLLECTORS = [
    AbuseIPDBCollector(),
    HoneypotCollector(),
    ShodanCollector(),
    CensysCollector(),
]

_last_run: dict[str, datetime] = {}
_last_count: dict[str, int] = {}


@router.get("/status", response_model=list[SourceStatus])
async def sources_status() -> list[SourceStatus]:
    settings = get_settings()
    return [
        SourceStatus(
            name="abuseipdb",
            enabled=bool(settings.abuseipdb_api_key),
            last_run=_last_run.get("abuseipdb"),
            events_collected=_last_count.get("abuseipdb", 0),
            message="Aktif" if settings.abuseipdb_api_key else "API key eksik",
        ),
        SourceStatus(
            name="honeypot",
            enabled=True,
            last_run=_last_run.get("honeypot"),
            events_collected=_last_count.get("honeypot", 0),
            message="Cowrie log izleyici",
        ),
        SourceStatus(
            name="shodan",
            enabled=bool(settings.shodan_api_key),
            last_run=_last_run.get("shodan"),
            events_collected=_last_count.get("shodan", 0),
            message="Aktif" if settings.shodan_api_key else "API key eksik",
        ),
        SourceStatus(
            name="censys",
            enabled=bool(settings.censys_token),
            last_run=_last_run.get("censys"),
            events_collected=_last_count.get("censys", 0),
            message="Aktif" if settings.censys_token else "Token eksik",
        ),
    ]


@router.post("/collect")
async def trigger_collection(db: AsyncSession = Depends(get_db)) -> dict:
    set_enrichment_ips([])
    total_new = 0
    total_skipped = 0
    by_source: dict[str, dict] = {}

    for collector in COLLECTORS:
        run_result = await collector.run(db)
        _last_run[collector.name] = datetime.now(timezone.utc)
        _last_count[collector.name] = run_result.new
        total_new += run_result.new
        total_skipped += run_result.skipped
        by_source[collector.name] = {
            "new": run_result.new,
            "skipped": run_result.skipped,
            "message": run_result.message,
        }

    await db.commit()

    if total_new > 0:
        await ws_manager.broadcast({"type": "new_threats", "count": total_new})

    return {
        "collected": total_new,
        "skipped": total_skipped,
        "scanned": total_new + total_skipped,
        "by_source": by_source,
        "summary": (
            f"{total_new} yeni kayıt, {total_skipped} atlandı (dedup)"
            if total_skipped
            else f"{total_new} yeni kayıt eklendi"
            if total_new
            else f"Yeni kayıt yok — {total_skipped} IP zaten veritabanında (son 1 saat)"
        ),
    }


async def scheduled_collection() -> None:
    set_enrichment_ips([])
    async with async_session() as db:
        total = 0
        for collector in COLLECTORS:
            try:
                run_result = await collector.run(db)
                _last_run[collector.name] = datetime.now(timezone.utc)
                _last_count[collector.name] = run_result.new
                total += run_result.new
            except Exception as exc:
                logger.error("Scheduled collection failed for %s: %s", collector.name, exc)
        await db.commit()
        if total > 0:
            await ws_manager.broadcast({"type": "new_threats", "count": total})
        logger.info("Scheduled collection complete: %d events", total)
