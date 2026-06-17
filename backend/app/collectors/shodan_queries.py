from dataclasses import dataclass

from app.models.threat import AttackType


@dataclass(frozen=True)
class ShodanGlobalQuery:
    query: str
    attack_type: str
    default_port: int
    label: str


# Shodan global keşif sorguları — her biri 1 API kredisi
GLOBAL_QUERIES: list[ShodanGlobalQuery] = [
    ShodanGlobalQuery(
        'port:6379 product:"Redis"',
        AttackType.EXPOSED_REDIS.value,
        6379,
        "Redis",
    ),
    ShodanGlobalQuery(
        "port:3389",
        AttackType.EXPOSED_RDP.value,
        3389,
        "RDP",
    ),
    ShodanGlobalQuery(
        'port:9200 product:"Elasticsearch"',
        AttackType.EXPOSED_ELASTICSEARCH.value,
        9200,
        "Elasticsearch",
    ),
    ShodanGlobalQuery(
        'port:27017 product:"MongoDB"',
        AttackType.EXPOSED_DATABASE.value,
        27017,
        "MongoDB",
    ),
    ShodanGlobalQuery(
        "port:445",
        AttackType.MALWARE.value,
        445,
        "SMB",
    ),
    ShodanGlobalQuery(
        "port:2375 product:Docker",
        AttackType.EXPOSED_DOCKER.value,
        2375,
        "Docker API",
    ),
]
