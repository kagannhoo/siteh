"""Collector'lar arası IP paylaşımı — AbuseIPDB'den gelen IP'ler Shodan/Censys ile zenginleştirilir."""

_enrichment_ips: list[str] = []


def set_enrichment_ips(ips: list[str]) -> None:
    global _enrichment_ips
    _enrichment_ips = list(dict.fromkeys(ips))  # sırayı koru, tekrarları sil


def get_enrichment_ips(limit: int = 15) -> list[str]:
    return _enrichment_ips[:limit]
