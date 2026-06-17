import json
import logging
from pathlib import Path

import aiohttp

from app.collectors.base import BaseCollector, CollectorResult
from app.collectors.helpers import threat_scope
from app.collectors.pipeline import set_enrichment_ips
from app.config import get_settings
from app.models.schemas import ThreatEventCreate
from app.models.threat import DataSource
from app.services.attack_classifier import resolve_attack_type
from app.services.geo import geo_service
from app.services.risk_scoring import calculate_risk_score

logger = logging.getLogger(__name__)


class AbuseIPDBCollector(BaseCollector):
    name = "abuseipdb"

    async def collect(self) -> CollectorResult:
        api_key = get_settings().abuseipdb_api_key
        if not api_key:
            return CollectorResult(message="ABUSEIPDB_API_KEY yapılandırılmamış")

        events: list[ThreatEventCreate] = []
        collected_ips: list[str] = []

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    "https://api.abuseipdb.com/api/v2/blacklist",
                    headers={"Key": api_key, "Accept": "application/json"},
                    params={"limit": 100, "confidenceMinimum": 75},
                    timeout=aiohttp.ClientTimeout(total=20),
                ) as resp:
                    if resp.status != 200:
                        body = await resp.text()
                        return CollectorResult(message=f"AbuseIPDB HTTP {resp.status}: {body[:120]}")

                    data = await resp.json()

                for item in data.get("data", []):
                    ip = item.get("ipAddress")
                    if not ip:
                        continue

                    collected_ips.append(ip)
                    confidence = item.get("abuseConfidenceScore", 0)
                    country_code = item.get("countryCode")

                    # Detaylı check — kategori ve rapor sayısı
                    detail = await self._check_ip(session, api_key, ip)
                    categories = detail.get("categories", []) if detail else []
                    total_reports = detail.get("totalReports") if detail else None
                    distinct_users = detail.get("numDistinctUsers") if detail else None

                    geo = await geo_service.lookup(ip)
                    attack_type = resolve_attack_type(abuse_categories=categories, port=22)

                    scope, scope_code = threat_scope()
                    events.append(
                        ThreatEventCreate(
                            source_ip=ip,
                            target_country=scope,
                            target_country_code=scope_code,
                            source_country=geo.country,
                            source_country_code=country_code or geo.country_code,
                            latitude=geo.latitude,
                            longitude=geo.longitude,
                            attack_type=attack_type,
                            port=22,
                            risk_score=calculate_risk_score(
                                abuse_confidence=confidence,
                                port=22,
                                total_reports=total_reports,
                                distinct_users=distinct_users,
                                source_count=1,
                            ),
                            data_source=DataSource.ABUSEIPDB.value,
                            abuse_confidence=confidence,
                            raw_data=json.dumps({**item, "categories": categories}),
                        )
                    )

            set_enrichment_ips(collected_ips)
            return CollectorResult(
                events=events,
                message=f"{len(events)} AbuseIPDB blacklist kaydı (min güven %75)",
            )
        except Exception as exc:
            logger.error("AbuseIPDB collector failed: %s", exc)
            return CollectorResult(message=str(exc))

    async def _check_ip(
        self,
        session: aiohttp.ClientSession,
        api_key: str,
        ip: str,
    ) -> dict | None:
        try:
            async with session.get(
                "https://api.abuseipdb.com/api/v2/check",
                headers={"Key": api_key, "Accept": "application/json"},
                params={"ipAddress": ip, "maxAgeInDays": 90},
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                if resp.status != 200:
                    return None
                return (await resp.json()).get("data")
        except Exception:
            return None


class HoneypotCollector(BaseCollector):
    name = "honeypot"

    async def collect(self) -> CollectorResult:
        log_path = Path(get_settings().cowrie_log_path)
        if not log_path.exists():
            return CollectorResult(message="Cowrie log bulunamadı — atlandı")

        events: list[ThreatEventCreate] = []
        try:
            lines = log_path.read_text(encoding="utf-8", errors="ignore").strip().splitlines()
            seen: set[str] = set()

            for line in lines[-200:]:
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if entry.get("eventid") not in ("cowrie.login.failed", "cowrie.command.input"):
                    continue

                src_ip = entry.get("src_ip")
                if not src_ip or src_ip in seen:
                    continue
                seen.add(src_ip)

                geo = await geo_service.lookup(src_ip)
                port = entry.get("dst_port", 22)
                scope, scope_code = threat_scope()
                events.append(
                    ThreatEventCreate(
                        source_ip=src_ip,
                        target_country=scope,
                        target_country_code=scope_code,
                        source_country=geo.country,
                        source_country_code=geo.country_code,
                        latitude=geo.latitude,
                        longitude=geo.longitude,
                        attack_type=resolve_attack_type(port=port),
                        port=port,
                        risk_score=calculate_risk_score(
                            abuse_confidence=85,
                            port=port,
                            total_reports=5,
                            distinct_users=1,
                            source_count=1,
                        ),
                        data_source=DataSource.HONEYPOT.value,
                        raw_data=line,
                    )
                )
            return CollectorResult(events=events, message=f"{len(events)} Cowrie honeypot olayı")
        except Exception as exc:
            logger.error("Honeypot collector failed: %s", exc)
            return CollectorResult(message=str(exc))
