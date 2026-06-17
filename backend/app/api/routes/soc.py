import logging
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.routes import sources as sources_route
from app.config import get_settings
from app.db.database import get_db
from app.models.schemas import AlertOut, SocStatus, TimelinePoint
from app.models.threat import ThreatEvent
from app.services.redis_bus import get_soc_metrics
from app.services.severity import risk_to_severity

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/soc", tags=["soc"])

_started_at = datetime.now(timezone.utc)


@router.get("/status", response_model=SocStatus)
async def soc_status(db: AsyncSession = Depends(get_db)) -> SocStatus:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    total_q = await db.execute(select(func.count(ThreatEvent.id)).where(ThreatEvent.created_at >= cutoff))
    total_24h = total_q.scalar() or 0

    critical_q = await db.execute(
        select(func.count(ThreatEvent.id)).where(
            ThreatEvent.created_at >= cutoff, ThreatEvent.risk_score >= 80
        )
    )
    critical_24h = critical_q.scalar() or 0

    hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
    recent_q = await db.execute(
        select(func.count(ThreatEvent.id)).where(ThreatEvent.created_at >= hour_ago)
    )
    events_last_hour = recent_q.scalar() or 0

    sources = await sources_route.sources_status()
    active_sources = sum(1 for s in sources if s.enabled)
    redis_metrics = await get_soc_metrics()

    uptime = datetime.now(timezone.utc) - _started_at
    hours = int(uptime.total_seconds() // 3600)
    minutes = int((uptime.total_seconds() % 3600) // 60)

    return SocStatus(
        platform="SİTEH",
        mode="global_soc",
        uptime=f"{hours}s {minutes}dk",
        events_24h=total_24h,
        critical_24h=critical_24h,
        events_last_hour=events_last_hour,
        active_sources=active_sources,
        total_sources=4,
        collector_interval_seconds=get_settings().collector_interval_seconds,
        redis_connected=redis_metrics.get("redis", False),
        sources=sources,
    )


@router.get("/alerts", response_model=list[AlertOut])
async def soc_alerts(
    hours: int = Query(24, ge=1, le=168),
    min_severity: str = Query("high", pattern="^(critical|high|medium|low)$"),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
) -> list[AlertOut]:
    severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1}
    min_level = severity_order[min_severity]

    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    result = await db.execute(
        select(ThreatEvent)
        .where(ThreatEvent.created_at >= cutoff)
        .order_by(desc(ThreatEvent.risk_score), desc(ThreatEvent.created_at))
        .limit(limit * 2)
    )
    events = result.scalars().all()

    alerts: list[AlertOut] = []
    for e in events:
        sev = risk_to_severity(e.risk_score)
        if severity_order[sev] < min_level:
            continue
        alerts.append(
            AlertOut(
                id=e.id,
                severity=sev,
                source_ip=e.source_ip,
                source_country=e.source_country,
                attack_type=e.attack_type,
                risk_score=e.risk_score,
                data_source=e.data_source,
                created_at=e.created_at,
                message=f"{sev.upper()}: {e.source_ip} ({e.source_country or '?'}) — {e.attack_type.replace('_', ' ')}",
            )
        )
        if len(alerts) >= limit:
            break
    return alerts


@router.get("/timeline", response_model=list[TimelinePoint])
async def soc_timeline(
    hours: int = Query(24, ge=1, le=168),
    db: AsyncSession = Depends(get_db),
) -> list[TimelinePoint]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    result = await db.execute(
        select(
            func.date_trunc("hour", ThreatEvent.created_at).label("bucket"),
            func.count(ThreatEvent.id),
            func.avg(ThreatEvent.risk_score),
        )
        .where(ThreatEvent.created_at >= cutoff)
        .group_by("bucket")
        .order_by("bucket")
    )

    return [
        TimelinePoint(
            hour=row[0].isoformat() if row[0] else "",
            count=row[1],
            avg_risk=round(float(row[2] or 0), 1),
        )
        for row in result.all()
    ]
