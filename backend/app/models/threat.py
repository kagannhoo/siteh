from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, Float, Index, Integer, String, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class AttackType(str, Enum):
    SSH_BRUTE_FORCE = "ssh_brute_force"
    HTTP_PROBE = "http_probe"
    FTP_BRUTE_FORCE = "ftp_brute_force"
    PORT_SCAN = "port_scan"
    SQL_INJECTION = "sql_injection"
    DDoS = "ddos"
    MALWARE = "malware"
    EXPOSED_REDIS = "exposed_redis"
    EXPOSED_RDP = "exposed_rdp"
    EXPOSED_ELASTICSEARCH = "exposed_elasticsearch"
    EXPOSED_DATABASE = "exposed_database"
    EXPOSED_DOCKER = "exposed_docker"
    OTHER = "other"


class DataSource(str, Enum):
    HONEYPOT = "honeypot"
    ABUSEIPDB = "abuseipdb"
    SHODAN = "shodan"
    CENSYS = "censys"


class ThreatEvent(Base):
    __tablename__ = "threat_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_ip: Mapped[str] = mapped_column(String(45), nullable=False, index=True)
    target_country: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    target_country_code: Mapped[str] = mapped_column(String(2), nullable=False, index=True)
    source_country: Mapped[str | None] = mapped_column(String(100), nullable=True)
    source_country_code: Mapped[str | None] = mapped_column(String(2), nullable=True, index=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    attack_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    port: Mapped[int | None] = mapped_column(Integer, nullable=True)
    risk_score: Mapped[float] = mapped_column(Float, default=0.0, index=True)
    data_source: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    abuse_confidence: Mapped[int | None] = mapped_column(Integer, nullable=True)
    raw_data: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), index=True
    )

    __table_args__ = (
        Index("ix_threat_events_country_time", "target_country_code", "created_at"),
        Index("ix_threat_events_source_time", "data_source", "created_at"),
    )
