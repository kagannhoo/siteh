import json
import logging

import aiohttp

from app.collectors.base import BaseCollector, CollectorResult
from app.collectors.helpers import threat_scope
from app.collectors.pipeline import get_enrichment_ips
from app.collectors.shodan_queries import GLOBAL_QUERIES, ShodanGlobalQuery
from app.config import get_settings
from app.models.schemas import ThreatEventCreate
from app.models.threat import DataSource
from app.services.attack_classifier import resolve_attack_type
from app.services.risk_scoring import calculate_risk_score

logger = logging.getLogger(__name__)

SHODAN_HOST = "https://api.shodan.io/shodan/host"
SHODAN_SEARCH = "https://api.shodan.io/shodan/host/search"


class ShodanCollector(BaseCollector):
    name = "shodan"

    async def collect(self) -> CollectorResult:
        api_key = get_settings().shodan_api_key
        if not api_key:
            return CollectorResult(message="SHODAN_API_KEY yapılandırılmamış")

        settings = get_settings()
        events: list[ThreatEventCreate] = []
        seen: set[str] = set()
        global_count = 0
        enrich_count = 0

        try:
            async with aiohttp.ClientSession() as session:
                if settings.shodan_global_search_enabled:
                    for query_def in GLOBAL_QUERIES:
                        matches = await self._search_global(
                            session,
                            api_key,
                            query_def,
                            settings.shodan_results_per_query,
                        )
                        for match in matches:
                            event = self._match_to_event(match, query_def)
                            if not event:
                                continue
                            key = f"{event.source_ip}:{event.port}"
                            if key in seen:
                                continue
                            seen.add(key)
                            events.append(event)
                            global_count += 1

                for ip in get_enrichment_ips(limit=settings.shodan_enrichment_limit):
                    event = await self._lookup_host(session, api_key, ip)
                    if not event:
                        continue
                    key = f"{event.source_ip}:{event.port}"
                    if key in seen:
                        continue
                    seen.add(key)
                    events.append(event)
                    enrich_count += 1

            parts: list[str] = []
            if global_count:
                parts.append(f"{global_count} global keşif")
            if enrich_count:
                parts.append(f"{enrich_count} IP zenginleştirme")
            message = ", ".join(parts) if parts else "Shodan sonuç yok"

            return CollectorResult(events=events, message=message)
        except Exception as exc:
            logger.error("Shodan collector failed: %s", exc)
            return CollectorResult(message=str(exc))

    async def _search_global(
        self,
        session: aiohttp.ClientSession,
        api_key: str,
        query_def: ShodanGlobalQuery,
        limit: int,
    ) -> list[dict]:
        async with session.get(
            SHODAN_SEARCH,
            params={"key": api_key, "query": query_def.query, "minify": "true"},
            timeout=aiohttp.ClientTimeout(total=20),
        ) as resp:
            if resp.status != 200:
                body = await resp.text()
                logger.warning(
                    "Shodan search [%s] HTTP %s: %s",
                    query_def.label,
                    resp.status,
                    body[:120],
                )
                return []
            data = await resp.json()

        matches = data.get("matches", [])
        return matches[:limit]

    def _match_to_event(
        self,
        match: dict,
        query_def: ShodanGlobalQuery,
    ) -> ThreatEventCreate | None:
        ip = match.get("ip_str")
        if not ip:
            return None

        port = match.get("port") or query_def.default_port
        product = match.get("product")
        location = match.get("location") or {}
        vulns = match.get("vulns") or []
        if isinstance(vulns, dict):
            vuln_list = list(vulns.keys())[:5]
            has_vulns = bool(vulns)
        else:
            vuln_list = list(vulns)[:5] if isinstance(vulns, list) else []
            has_vulns = bool(vuln_list)

        attack_type = query_def.attack_type
        if not product:
            attack_type = resolve_attack_type(
                port=port,
                shodan_product=product,
            )

        scope, scope_code = threat_scope()
        return ThreatEventCreate(
            source_ip=ip,
            target_country=scope,
            target_country_code=scope_code,
            source_country=location.get("country_name"),
            source_country_code=location.get("country_code"),
            latitude=location.get("latitude"),
            longitude=location.get("longitude"),
            attack_type=attack_type,
            port=port,
            risk_score=calculate_risk_score(
                abuse_confidence=72,
                port=port,
                source_count=1,
                has_vulns=has_vulns,
            ),
            data_source=DataSource.SHODAN.value,
            raw_data=json.dumps({
                "query": query_def.query,
                "label": query_def.label,
                "product": product,
                "org": match.get("org"),
                "vulns": vuln_list,
                "shodan_module": match.get("_shodan", {}).get("module"),
            }),
        )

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

        scope, scope_code = threat_scope()
        return ThreatEventCreate(
            source_ip=ip,
            target_country=scope,
            target_country_code=scope_code,
            source_country=data.get("country_name"),
            source_country_code=country_code,
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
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
                "enrichment": True,
            }),
        )
