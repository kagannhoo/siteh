from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field, computed_field

from app.services.severity import risk_to_severity


class ThreatEventCreate(BaseModel):
    source_ip: str
    target_country: str
    target_country_code: str
    source_country: str | None = None
    source_country_code: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    attack_type: str
    port: int | None = None
    risk_score: float = 0.0
    data_source: str
    abuse_confidence: int | None = None
    raw_data: str | None = None


class ThreatEventOut(BaseModel):
    id: int
    source_ip: str
    target_country: str
    target_country_code: str
    source_country: str | None
    source_country_code: str | None
    latitude: float | None
    longitude: float | None
    attack_type: str
    port: int | None
    risk_score: float
    data_source: str
    abuse_confidence: int | None
    created_at: datetime

    @computed_field
    @property
    def severity(self) -> str:
        return risk_to_severity(self.risk_score)

    model_config = {"from_attributes": True}


class CountryStats(BaseModel):
    country_code: str
    country_name: str
    attack_count: int
    avg_risk_score: float
    top_attack_type: str | None = None


class DashboardStats(BaseModel):
    total_attacks_24h: int
    unique_ips_24h: int
    top_source_country: str | None
    top_attack_type: str | None
    avg_risk_score: float
    attacks_by_type: dict[str, int]
    attacks_by_country: list[CountryStats]


class RiskAnalysis(BaseModel):
    overall_risk: float = Field(ge=0, le=100)
    trend: str
    active_countries: list[CountryStats]
    summary: str


class SourceStatus(BaseModel):
    name: str
    enabled: bool
    last_run: datetime | None
    events_collected: int
    message: str


class AlertOut(BaseModel):
    id: int
    severity: Literal["critical", "high", "medium", "low"]
    source_ip: str
    source_country: str | None
    attack_type: str
    risk_score: float
    data_source: str
    created_at: datetime
    message: str


class TimelinePoint(BaseModel):
    hour: str
    count: int
    avg_risk: float


class SocStatus(BaseModel):
    platform: str
    mode: str
    uptime: str
    events_24h: int
    critical_24h: int
    events_last_hour: int
    active_sources: int
    total_sources: int
    collector_interval_seconds: int
    redis_connected: bool
    sources: list[SourceStatus]
