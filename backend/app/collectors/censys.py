import json
import logging

import aiohttp

from app.collectors.base import BaseCollector, CollectorResult
from app.collectors.helpers import threat_scope
from app.collectors.pipeline import get_enrichment_ips
from app.config import get_settings
from app.models.schemas import ThreatEventCreate
from app.models.threat import DataSource
from app.services.attack_classifier import resolve_attack_type
from app.services.risk_scoring import calculate_risk_score

logger = logging.getLogger(__name__)

CENSYS_BASE = "https://api.platform.censys.io/v3/global/asset/host"
HOST_ACCEPT = "application/vnd.censys.api.v3.host.v1+json"

RISKY_PORTS = {22, 23, 3389, 445, 21, 3306, 5432, 6379, 27017}


class CensysCollector(BaseCollector):
    name = "censys"

    async def collect(self) -> CollectorResult:
        settings = get_settings()
        token = settings.censys_token
        if not token:
            return CollectorResult(message="CENSYS_API_TOKEN yapılandırılmamış")

        ips = get_enrichment_ips(limit=8)
        if not ips:
            return CollectorResult(message="Zenginleştirilecek IP yok — önce AbuseIPDB çalışmalı")

        events: list[ThreatEventCreate] = []
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": HOST_ACCEPT,
        }
        if settings.censys_organization_id:
            headers["X-Organization-ID"] = settings.censys_organization_id

        try:
            async with aiohttp.ClientSession() as session:
                for ip in ips:
                    event = await self._lookup_host(session, headers, ip)
                    if event:
                        events.append(event)

            return CollectorResult(
                events=events,
                message=f"{len(events)} Censys Platform doğrulaması",
            )
        except Exception as exc:
            logger.error("Censys collector failed: %s", exc)
            return CollectorResult(message=str(exc))

    async def _lookup_host(
        self,
        session: aiohttp.ClientSession,
        headers: dict[str, str],
        ip: str,
    ) -> ThreatEventCreate | None:
        url = f"{CENSYS_BASE}/{ip}"
        async with session.get(url, headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as resp:
            if resp.status in (401, 403, 404):
                return None
            if resp.status != 200:
                logger.debug("Censys %s → HTTP %s", ip, resp.status)
                return None
            data = await resp.json()

        resource = data.get("result", {}).get("resource", {})
        location = resource.get("location", {})
        coords = location.get("coordinates", {})
        services = resource.get("services", [])

        port = None
        for svc in services:
            svc_port = svc.get("port")
            if svc_port in RISKY_PORTS:
                port = svc_port
                break
        if not port and services:
            port = services[0].get("port")

        attack_type = resolve_attack_type(port=port)

        scope, scope_code = threat_scope()
        return ThreatEventCreate(
            source_ip=ip,
            target_country=scope,
            target_country_code=scope_code,
            source_country=location.get("country"),
            source_country_code=location.get("country_code"),
            latitude=coords.get("latitude"),
            longitude=coords.get("longitude"),
            attack_type=attack_type,
            port=port,
            risk_score=calculate_risk_score(
                abuse_confidence=65,
                port=port,
                source_count=2,
            ),
            data_source=DataSource.CENSYS.value,
            raw_data=json.dumps({
                "ip": ip,
                "service_count": resource.get("service_count", 0),
                "services": [s.get("port") for s in services[:5]],
            }),
        )
