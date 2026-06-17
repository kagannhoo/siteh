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

SHODAN_HOST = "https://api.shodan.io/shodan/host"


class ShodanCollector(BaseCollector):
    name = "shodan"

    async def collect(self) -> CollectorResult:
        api_key = get_settings().shodan_api_key
        if not api_key:
            return CollectorResult(message="SHODAN_API_KEY yapılandırılmamış")

        ips = get_enrichment_ips(limit=10)
        if not ips:
            return CollectorResult(message="Zenginleştirilecek IP yok — önce AbuseIPDB çalışmalı")

        events: list[ThreatEventCreate] = []

        try:
            async with aiohttp.ClientSession() as session:
                for ip in ips:
                    event = await self._lookup_host(session, api_key, ip)
                    if event:
                        events.append(event)

            return CollectorResult(
                events=events,
                message=f"{len(events)} Shodan host doğrulaması",
            )
        except Exception as exc:
            logger.error("Shodan collector failed: %s", exc)
            return CollectorResult(message=str(exc))

    async def _lookup_host(
        self,
        session: aiohttp.ClientSession,
        api_key: str,
        ip: str,
    ) -> ThreatEventCreate | None:
        url = f"{SHODAN_HOST}/{ip}"
        async with session.get(
            url,
            params={"key": api_key},
            timeout=aiohttp.ClientTimeout(total=15),
        ) as resp:
            if resp.status == 404:
                return None
            if resp.status != 200:
                logger.debug("Shodan %s → HTTP %s", ip, resp.status)
                return None
            data = await resp.json()

        ports = data.get("ports", [])
        port = ports[0] if ports else None
        product = None
        vulns = data.get("vulns") or []
        if isinstance(vulns, dict):
            vuln_list = list(vulns.keys())[:5]
            has_vulns = bool(vulns)
        else:
            vuln_list = list(vulns)[:5] if isinstance(vulns, list) else []
            has_vulns = bool(vuln_list)

        for item in data.get("data", []):
            if item.get("port") == port or not product:
                product = item.get("product") or item.get("_shodan", {}).get("module")
                if not port:
                    port = item.get("port")

        attack_type = resolve_attack_type(port=port, shodan_product=product)
        country_code = data.get("country_code")
        lat = data.get("latitude")
        lon = data.get("longitude")

        scope, scope_code = threat_scope()
        return ThreatEventCreate(
            source_ip=ip,
            target_country=scope,
            target_country_code=scope_code,
            source_country=data.get("country_name"),
            source_country_code=country_code,
            latitude=lat,
            longitude=lon,
            attack_type=attack_type,
            port=port,
            risk_score=calculate_risk_score(
                abuse_confidence=70,
                port=port,
                source_count=2,
                has_vulns=has_vulns,
            ),
            data_source=DataSource.SHODAN.value,
            raw_data=json.dumps({
                "ports": ports,
                "vulns": vuln_list,
                "product": product,
                "org": data.get("org"),
            }),
        )
