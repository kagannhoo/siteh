from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Proje kökündeki .env dosyasını oku (backend/ içinden çalıştırılsa bile)
ROOT_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = ROOT_DIR / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE) if ENV_FILE.exists() else ".env",
        extra="ignore",
    )

    database_url: str = "postgresql+asyncpg://threatmap:threatmap_secret@localhost:5432/threatmap"
    redis_url: str = "redis://localhost:6379/0"

    abuseipdb_api_key: str = ""
    shodan_api_key: str = ""
    censys_api_token: str = ""
    censys_organization_id: str = ""
    # Eski format — geriye uyumluluk için tutuldu
    censys_api_id: str = ""
    censys_api_secret: str = ""
    openai_api_key: str = ""

    geoip_db_path: str = "./data/GeoLite2-City.mmdb"
    cowrie_log_path: str = "./data/cowrie/cowrie.json"

    backend_cors_origins: str = "http://localhost:5173"
    collector_interval_seconds: int = 300
    monitored_scope: str = "Global"
    monitored_scope_code: str = "GL"
    shodan_global_search_enabled: bool = True
    shodan_results_per_query: int = 20
    shodan_enrichment_limit: int = 5

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.backend_cors_origins.split(",") if o.strip()]

    @property
    def censys_token(self) -> str:
        """Censys Platform PAT — tek token yeterli, secret gerekmez."""
        if self.censys_api_token:
            return self.censys_api_token
        # Kullanıcı token'ı eski CENSYS_API_ID alanına yazmış olabilir
        if self.censys_api_id.startswith("censys_"):
            return self.censys_api_id
        return ""


@lru_cache
def get_settings() -> Settings:
    return Settings()
