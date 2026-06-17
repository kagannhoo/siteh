import json
import logging
from typing import Any

import redis.asyncio as aioredis

from app.config import get_settings

logger = logging.getLogger(__name__)

_redis: aioredis.Redis | None = None
CHANNEL = "siteh:threats"


async def get_redis() -> aioredis.Redis | None:
    global _redis
    if _redis is not None:
        return _redis
    try:
        _redis = aioredis.from_url(get_settings().redis_url, decode_responses=True)
        await _redis.ping()
        return _redis
    except Exception as exc:
        logger.warning("Redis unavailable: %s", exc)
        _redis = None
        return None


async def publish_event(event: dict[str, Any]) -> None:
    client = await get_redis()
    if not client:
        return
    try:
        await client.publish(CHANNEL, json.dumps(event, default=str))
        await client.set("siteh:last_event_at", event.get("created_at", ""))
        await client.incr("siteh:events_total")
    except Exception as exc:
        logger.debug("Redis publish failed: %s", exc)


async def get_soc_metrics() -> dict[str, Any]:
    client = await get_redis()
    if not client:
        return {"redis": False}
    try:
        total = await client.get("siteh:events_total")
        last = await client.get("siteh:last_event_at")
        return {"redis": True, "events_published": int(total or 0), "last_event_at": last}
    except Exception:
        return {"redis": False}
