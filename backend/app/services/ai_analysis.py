import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import CountryStats, DashboardStats, RiskAnalysis
from app.models.threat import ThreatEvent

logger = logging.getLogger(__name__)


async def get_dashboard_stats(db: AsyncSession, hours: int = 24) -> DashboardStats:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)

    total_q = await db.execute(
        select(func.count(ThreatEvent.id)).where(ThreatEvent.created_at >= cutoff)
    )
    total_attacks = total_q.scalar() or 0

    unique_q = await db.execute(
        select(func.count(func.distinct(ThreatEvent.source_ip))).where(
            ThreatEvent.created_at >= cutoff
        )
    )
    unique_ips = unique_q.scalar() or 0

    avg_q = await db.execute(
        select(func.avg(ThreatEvent.risk_score)).where(ThreatEvent.created_at >= cutoff)
    )
    avg_risk = round(float(avg_q.scalar() or 0), 1)

    type_q = await db.execute(
        select(ThreatEvent.attack_type, func.count(ThreatEvent.id))
        .where(ThreatEvent.created_at >= cutoff)
        .group_by(ThreatEvent.attack_type)
        .order_by(func.count(ThreatEvent.id).desc())
    )
    attacks_by_type = {row[0]: row[1] for row in type_q.all()}
    top_attack_type = next(iter(attacks_by_type), None)

    country_q = await db.execute(
        select(
            ThreatEvent.source_country_code,
            ThreatEvent.source_country,
            func.count(ThreatEvent.id),
            func.avg(ThreatEvent.risk_score),
        )
        .where(
            ThreatEvent.created_at >= cutoff,
            ThreatEvent.source_country_code.isnot(None),
        )
        .group_by(ThreatEvent.source_country_code, ThreatEvent.source_country)
        .order_by(func.count(ThreatEvent.id).desc())
        .limit(20)
    )
    attacks_by_country = [
        CountryStats(
            country_code=row[0] or "??",
            country_name=row[1] or "Bilinmiyor",
            attack_count=row[2],
            avg_risk_score=round(float(row[3] or 0), 1),
        )
        for row in country_q.all()
    ]

    source_q = await db.execute(
        select(ThreatEvent.source_country, func.count(ThreatEvent.id))
        .where(ThreatEvent.created_at >= cutoff, ThreatEvent.source_country.isnot(None))
        .group_by(ThreatEvent.source_country)
        .order_by(func.count(ThreatEvent.id).desc())
        .limit(1)
    )
    top_source = source_q.first()
    top_source_country = top_source[0] if top_source else None

    return DashboardStats(
        total_attacks_24h=total_attacks,
        unique_ips_24h=unique_ips,
        top_source_country=top_source_country,
        top_attack_type=top_attack_type,
        avg_risk_score=avg_risk,
        attacks_by_type=attacks_by_type,
        attacks_by_country=attacks_by_country,
    )


async def get_risk_analysis(db: AsyncSession) -> RiskAnalysis:
    stats = await get_dashboard_stats(db, hours=24)

    overall_risk = stats.avg_risk_score
    if overall_risk >= 70:
        trend = "kritik"
    elif overall_risk >= 45:
        trend = "yükseliş"
    elif overall_risk >= 25:
        trend = "stabil"
    else:
        trend = "düşük"

    active = stats.attacks_by_country[:5]
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)

    confirmed_q = await db.execute(
        select(ThreatEvent.source_ip, func.count(func.distinct(ThreatEvent.data_source)))
        .where(ThreatEvent.created_at >= cutoff)
        .group_by(ThreatEvent.source_ip)
        .having(func.count(func.distinct(ThreatEvent.data_source)) >= 2)
    )
    multi_confirmed = len(confirmed_q.all())

    summary_parts = [
        f"Son 24 saatte {stats.total_attacks_24h} tehdit kaydı ({stats.unique_ips_24h} benzersiz IP).",
        f"Ortalama risk skoru: {stats.avg_risk_score}/100.",
        f"{multi_confirmed} IP çoklu kaynakla doğrulandı.",
    ]
    if stats.top_source_country:
        summary_parts.append(f"En aktif kaynak: {stats.top_source_country}.")
    if stats.top_attack_type:
        summary_parts.append(f"Baskın vektör: {stats.top_attack_type.replace('_', ' ')}.")

    return RiskAnalysis(
        overall_risk=overall_risk,
        trend=trend,
        active_countries=active,
        summary=" ".join(summary_parts),
    )
