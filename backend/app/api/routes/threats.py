import logging
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.models.schemas import ThreatEventOut
from app.models.threat import ThreatEvent

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/threats", tags=["threats"])


@router.get("", response_model=list[ThreatEventOut])
async def list_threats(
    hours: int = Query(24, ge=1, le=168),
    country: str | None = Query(None, description="Kaynak ülke kodu e.g. CN, RU, US"),
    attack_type: str | None = None,
    limit: int = Query(200, ge=1, le=1000),
    db: AsyncSession = Depends(get_db),
) -> list[ThreatEvent]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    query = (
        select(ThreatEvent)
        .where(ThreatEvent.created_at >= cutoff)
        .order_by(desc(ThreatEvent.created_at))
        .limit(limit)
    )
    if country:
        query = query.where(ThreatEvent.source_country_code == country.upper())
    if attack_type:
        query = query.where(ThreatEvent.attack_type == attack_type)

    result = await db.execute(query)
    return list(result.scalars().all())


@router.get("/map")
async def map_data(
    hours: int = Query(24, ge=1, le=168),
    country: str | None = Query(None, description="Kaynak ülke kodu ile filtrele"),
    db: AsyncSession = Depends(get_db),
) -> dict:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    filters = [
        ThreatEvent.created_at >= cutoff,
        ThreatEvent.latitude.isnot(None),
        ThreatEvent.longitude.isnot(None),
    ]
    if country:
        filters.append(ThreatEvent.source_country_code == country.upper())

    result = await db.execute(
        select(
            ThreatEvent.source_country_code,
            ThreatEvent.source_country,
            ThreatEvent.latitude,
            ThreatEvent.longitude,
            ThreatEvent.attack_type,
            ThreatEvent.risk_score,
            ThreatEvent.source_ip,
            func.count(ThreatEvent.id).label("count"),
        )
        .where(*filters)
        .group_by(
            ThreatEvent.source_country_code,
            ThreatEvent.source_country,
            ThreatEvent.latitude,
            ThreatEvent.longitude,
            ThreatEvent.attack_type,
            ThreatEvent.risk_score,
            ThreatEvent.source_ip,
        )
        .order_by(desc("count"))
        .limit(500)
    )

    points = []
    for row in result.all():
        points.append(
            {
                "country_code": row[0],
                "country": row[1],
                "lat": row[2],
                "lng": row[3],
                "attack_type": row[4],
                "risk_score": row[5],
                "source_ip": row[6],
                "count": row[7],
            }
        )

    return {"points": points, "total": len(points), "country_filter": country}
