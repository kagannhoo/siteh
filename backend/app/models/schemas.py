from datetime import datetime

from pydantic import BaseModel, Field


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
