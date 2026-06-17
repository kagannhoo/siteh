import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import ThreatEventCreate
from app.services.redis_bus import publish_event
from app.services.severity import risk_to_severity
from app.websocket.manager import ws_manager

logger = logging.getLogger(__name__)

DEDUP_WINDOW_HOURS = 1


@dataclass
class CollectorResult:
    events: list[ThreatEventCreate] = field(default_factory=list)
    message: str = "ok"


@dataclass
class CollectorRunResult:
    new: int = 0
    skipped: int = 0
    message: str = "ok"


class BaseCollector(ABC):
    name: str = "base"

    @abstractmethod
    async def collect(self) -> CollectorResult:
        pass

    async def run(self, db: AsyncSession) -> CollectorRunResult:
        from app.models.threat import ThreatEvent

        result = await self.collect()
        cutoff = datetime.now(timezone.utc) - timedelta(hours=DEDUP_WINDOW_HOURS)
        new = 0
        skipped = 0

        for event_data in result.events:
            exists = await db.execute(
                select(ThreatEvent.id).where(
                    ThreatEvent.source_ip == event_data.source_ip,
                    ThreatEvent.data_source == event_data.data_source,
                    ThreatEvent.attack_type == event_data.attack_type,
                    ThreatEvent.created_at >= cutoff,
                ).limit(1)
            )
            if exists.scalar():
                skipped += 1
                continue

            event = ThreatEvent(**event_data.model_dump())
            db.add(event)
            await db.flush()
            await db.refresh(event)
            new += 1

            payload = {
                "type": "threat",
                "id": event.id,
                "source_ip": event.source_ip,
                "source_country": event.source_country,
                "source_country_code": event.source_country_code,
                "attack_type": event.attack_type,
                "risk_score": event.risk_score,
                "severity": risk_to_severity(event.risk_score),
                "data_source": event.data_source,
                "created_at": event.created_at.isoformat() if event.created_at else None,
            }
            await publish_event(payload)
            await ws_manager.broadcast(payload)

        logger.info(
            "Collector %s: %d new, %d deduped — %s",
            self.name, new, skipped, result.message,
        )
        return CollectorRunResult(new=new, skipped=skipped, message=result.message)
