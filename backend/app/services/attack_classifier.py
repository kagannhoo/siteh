from app.models.threat import AttackType

# AbuseIPDB kategori kodları → saldırı türü
# https://docs.abuseipdb.com/#categories
ABUSE_CATEGORY_MAP: dict[int, AttackType] = {
    3: AttackType.FTP_BRUTE_FORCE,
    4: AttackType.DDoS,
    5: AttackType.SSH_BRUTE_FORCE,
    6: AttackType.HTTP_PROBE,
    7: AttackType.SQL_INJECTION,
    8: AttackType.PORT_SCAN,
    9: AttackType.PORT_SCAN,
    10: AttackType.HTTP_PROBE,
    11: AttackType.SSH_BRUTE_FORCE,
    12: AttackType.MALWARE,
    13: AttackType.SSH_BRUTE_FORCE,
    14: AttackType.PORT_SCAN,
    15: AttackType.HTTP_PROBE,
    16: AttackType.SSH_BRUTE_FORCE,
    18: AttackType.SSH_BRUTE_FORCE,
    19: AttackType.PORT_SCAN,
    20: AttackType.SSH_BRUTE_FORCE,
    21: AttackType.SSH_BRUTE_FORCE,
    22: AttackType.SSH_BRUTE_FORCE,
    23: AttackType.MALWARE,
}

PORT_ATTACK_MAP: dict[int, AttackType] = {
    22: AttackType.SSH_BRUTE_FORCE,
    23: AttackType.SSH_BRUTE_FORCE,
    21: AttackType.FTP_BRUTE_FORCE,
    80: AttackType.HTTP_PROBE,
    443: AttackType.HTTP_PROBE,
    8080: AttackType.HTTP_PROBE,
    3306: AttackType.SQL_INJECTION,
    1433: AttackType.SQL_INJECTION,
    5432: AttackType.SQL_INJECTION,
    3389: AttackType.EXPOSED_RDP,
    445: AttackType.MALWARE,
    6379: AttackType.EXPOSED_REDIS,
    9200: AttackType.EXPOSED_ELASTICSEARCH,
    27017: AttackType.EXPOSED_DATABASE,
    2375: AttackType.EXPOSED_DOCKER,
    5984: AttackType.EXPOSED_DATABASE,
}


def classify_from_abuse_categories(categories: list[int] | None) -> str | None:
    if not categories:
        return None
    for cat in categories:
        if cat in ABUSE_CATEGORY_MAP:
            return ABUSE_CATEGORY_MAP[cat].value
    return None


def classify_from_port(port: int | None) -> str:
    if port and port in PORT_ATTACK_MAP:
        return PORT_ATTACK_MAP[port].value
    if port:
        return AttackType.PORT_SCAN.value
    return AttackType.OTHER.value


def classify_from_shodan_product(product: str | None) -> str | None:
    if not product:
        return None
    p = product.lower()
    if "ssh" in p or "openssh" in p:
        return AttackType.SSH_BRUTE_FORCE.value
    if "ftp" in p:
        return AttackType.FTP_BRUTE_FORCE.value
    if "mysql" in p or "mariadb" in p or "postgres" in p or "mssql" in p:
        return AttackType.SQL_INJECTION.value
    if "apache" in p or "nginx" in p or "iis" in p:
        return AttackType.HTTP_PROBE.value
    if "redis" in p:
        return AttackType.EXPOSED_REDIS.value
    if "elastic" in p or "kibana" in p:
        return AttackType.EXPOSED_ELASTICSEARCH.value
    if "mongo" in p:
        return AttackType.EXPOSED_DATABASE.value
    if "docker" in p:
        return AttackType.EXPOSED_DOCKER.value
    return None


def resolve_attack_type(
  *,
    abuse_categories: list[int] | None = None,
    port: int | None = None,
    shodan_product: str | None = None,
) -> str:
    """Çok kaynaklı sınıflandırma — öncelik: AbuseIPDB kategori > Shodan ürün > port."""
    from_cat = classify_from_abuse_categories(abuse_categories)
    if from_cat:
        return from_cat
    from_product = classify_from_shodan_product(shodan_product)
    if from_product:
        return from_product
    return classify_from_port(port)
