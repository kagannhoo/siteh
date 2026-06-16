import logging
from dataclasses import dataclass
from pathlib import Path

import aiohttp
import geoip2.database
import geoip2.errors

from app.config import get_settings

logger = logging.getLogger(__name__)


@dataclass
class GeoLocation:
    country: str | None = None
    country_code: str | None = None
    city: str | None = None
    latitude: float | None = None
    longitude: float | None = None


class GeoService:
    def __init__(self) -> None:
        self._reader: geoip2.database.Reader | None = None
        self._init_maxmind()

    def _init_maxmind(self) -> None:
        db_path = Path(get_settings().geoip_db_path)
        if db_path.exists():
            try:
                self._reader = geoip2.database.Reader(str(db_path))
                logger.info("MaxMind GeoIP database loaded: %s", db_path)
            except Exception as exc:
                logger.warning("Failed to load GeoIP DB: %s", exc)

    async def lookup(self, ip: str) -> GeoLocation:
        if self._reader:
            try:
                response = self._reader.city(ip)
                return GeoLocation(
                    country=response.country.name,
                    country_code=response.country.iso_code,
                    city=response.city.name,
                    latitude=response.location.latitude,
                    longitude=response.location.longitude,
                )
            except geoip2.errors.AddressNotFoundError:
                pass
            except Exception as exc:
                logger.debug("MaxMind lookup failed for %s: %s", ip, exc)

        return await self._lookup_ip_api(ip)

    async def _lookup_ip_api(self, ip: str) -> GeoLocation:
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"http://ip-api.com/json/{ip}",
                    params={"fields": "status,country,countryCode,city,lat,lon"},
                    timeout=aiohttp.ClientTimeout(total=5),
                ) as resp:
                    if resp.status != 200:
                        return GeoLocation()
                    data = await resp.json()
                    if data.get("status") != "success":
                        return GeoLocation()
                    return GeoLocation(
                        country=data.get("country"),
                        country_code=data.get("countryCode"),
                        city=data.get("city"),
                        latitude=data.get("lat"),
                        longitude=data.get("lon"),
                    )
        except Exception as exc:
            logger.debug("ip-api lookup failed for %s: %s", ip, exc)
            return GeoLocation()


geo_service = GeoService()
