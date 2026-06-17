# SİTEH

**S**iber **İ**stihbarat **T**ehdit **H**aritası — Global SOC Platform

Gerçek zamanlı siber tehdit izleme ve görselleştirme platformu. AbuseIPDB, Shodan ve Censys verilerini birleştirerek dünya çapında tehditleri 7/24 izler, çok faktörlü risk skoru hesaplar ve SOC düzeyinde uyarı üretir.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-blue.svg)
![SOC](https://img.shields.io/badge/mode-Global%20SOC-red.svg)

## Özellikler

### Global Tehdit İzleme
- AbuseIPDB, Shodan, Censys çoklu kaynak entegrasyonu
- Dünya haritasında gerçek zamanlı saldırı kaynakları
- Otomatik veri toplama (yapılandırılabilir aralık, varsayılan 5 dk)
- WebSocket + Redis Pub/Sub ile canlı olay akışı

### SOC Yetenekleri
- **Uyarı seviyeleri:** critical / high / medium / low
- **SOC dashboard:** 24s olay sayısı, kritik uyarılar, kaynak sağlığı
- **Canlı akış:** WebSocket ile anlık tehdit bildirimleri
- **Timeline:** Saatlik tehdit grafiği
- **Çoklu kaynak doğrulama:** Aynı IP birden fazla kaynakta tespit edilirse risk artar

### Risk Motoru
| Bileşen | Ağırlık |
|---------|---------|
| AbuseIPDB güven skoru | %35 |
| Port kritikliği | %25 |
| Rapor hacmi / çeşitlilik | %20 |
| Çoklu kaynak doğrulaması | %15 |
| Bilinen zafiyet | %5 |

## Hızlı Başlangıç

```bash
cp .env.example .env
# API anahtarlarını .env dosyasına ekleyin

docker compose up --build -d
```

- **SOC Dashboard:** http://localhost:5173
- **API Docs:** http://localhost:8000/docs
- **SOC Status:** http://localhost:8000/api/soc/status

## API Anahtarları

| Değişken | Zorunlu | Açıklama |
|----------|---------|----------|
| `ABUSEIPDB_API_KEY` | Evet | Birincil tehdit kaynağı |
| `SHODAN_API_KEY` | Önerilen | Host zenginleştirme |
| `CENSYS_API_TOKEN` | Önerilen | Platform API doğrulama |

## Mimari

```
[AbuseIPDB] ──→ IP Pipeline ──→ [Shodan + Censys Zenginleştirme]
                    ↓
         PostgreSQL + TimescaleDB
                    ↓
         Redis Pub/Sub + FastAPI WebSocket
                    ↓
              React SOC Dashboard
```

## Geliştirici

**Kağan**

## Kaynakça

[SOURCES.md](SOURCES.md)

## Lisans

MIT License — Copyright (c) 2026 Kağan
