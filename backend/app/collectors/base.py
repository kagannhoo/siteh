import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.schemas import ThreatEventCreate

logger = logging.getLogger(__name__)

DEDUP_WINDOW_HOURS = 1


@dataclass
class CollectorResult:
    events: list[ThreatEventCreate] = field(default_factory=list)
    message: str = "ok"


class BaseCollector(ABC):
    name: str = "base"

    @abstractmethod
    async def collect(self) -> CollectorResult:
        pass

    async def run(self, db: AsyncSession) -> int:
        from app.models.threat import ThreatEvent

        result = await self.collect()
        cutoff = datetime.now(timezone.utc) - timedelta(hours=DEDUP_WINDOW_HOURS)
        count = 0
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
            count += 1

        await db.flush()
        logger.info(
            "Collector %s: %d new, %d deduped — %s",
            self.name, count, skipped, result.message,
        )
        return count
