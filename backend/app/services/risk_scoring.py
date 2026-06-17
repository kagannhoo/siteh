"""SİTEH çok faktörlü risk skoru (0–100).

Bileşenler:
  - AbuseIPDB güven skoru (35%)
  - Port kritikliği (25%)
  - Rapor hacmi / çeşitlilik (20%)
  - Çoklu kaynak doğrulaması (15%)
  - Bilinen zafiyet varlığı (5%)
"""

CRITICAL_PORTS = {22, 23, 3389, 445, 1433, 3306, 5432, 6379, 27017, 9200, 2375, 5984, 21}
HIGH_PORTS = {80, 443, 8080, 8443, 5900, 161}


def calculate_risk_score(
    *,
    abuse_confidence: int | None = None,
    port: int | None = None,
    total_reports: int | None = None,
    distinct_users: int | None = None,
    source_count: int = 1,
    has_vulns: bool = False,
) -> float:
    # AbuseIPDB güven skoru (0–35)
    confidence = abuse_confidence if abuse_confidence is not None else 0
    abuse_component = (confidence / 100) * 35

    # Port kritikliği (0–25)
    if port in CRITICAL_PORTS:
        port_component = 25.0
    elif port in HIGH_PORTS:
        port_component = 15.0
    elif port:
        port_component = 8.0
    else:
        port_component = 3.0

    # Rapor hacmi (0–20)
    reports = total_reports or 0
    users = distinct_users or 0
    report_component = min((reports / 50) * 12 + (users / 10) * 8, 20.0)

    # Çoklu kaynak doğrulaması (0–15)
    multi_source_component = min((source_count - 1) / 2, 1.0) * 15

    # Zafiyet bonusu (0–5)
    vuln_component = 5.0 if has_vulns else 0.0

    total = (
        abuse_component
        + port_component
        + report_component
        + multi_source_component
        + vuln_component
    )
    return round(min(total, 100.0), 1)
