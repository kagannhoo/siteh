# SİTEH

**S**iber **İ**stihbarat **T**ehdit **H**aritası

Gerçek zamanlı siber tehdit görselleştirme platformu. AbuseIPDB, Shodan ve Censys verilerini birleştirerek dünya haritasında canlı tehdit analizi sunar.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-blue.svg)
![React](https://img.shields.io/badge/react-18-blue.svg)

## Özellikler

- **Gerçek veri** — AbuseIPDB blacklist, Shodan ve Censys çoklu kaynak doğrulama
- **Çok faktörlü risk skoru** — itibar, port kritikliği, rapor hacmi, çoklu kaynak bonusu
- **Akıllı sınıflandırma** — AbuseIPDB kategorileri + Shodan ürün + port analizi
- **Canlı harita** — risk skoruna göre renkli saldırı noktaları
- **WebSocket** — anlık veri güncelleme
- **Dedup** — 1 saatlik pencerede tekrarlayan kayıtlar filtrelenir

## Hızlı Başlangıç

### 1. Ortam dosyası

```bash
cp .env.example .env
# .env dosyasına API anahtarlarınızı ekleyin
```

### 2. Docker ile çalıştır

```bash
docker compose up --build
```

- **Harita:** http://localhost:5173
- **API:** http://localhost:8000/docs

### 3. Lokal geliştirme

```bash
# Veritabanı
docker compose up postgres redis -d

# Backend
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Frontend
cd frontend
npm install
npm run dev
```

## API Anahtarları

| Değişken | Kaynak | Zorunlu |
|----------|--------|---------|
| `ABUSEIPDB_API_KEY` | [abuseipdb.com/account/api](https://www.abuseipdb.com/account/api) | Evet |
| `SHODAN_API_KEY` | [account.shodan.io](https://account.shodan.io/) | Önerilen |
| `CENSYS_API_TOKEN` | [platform.censys.io](https://platform.censys.io) → API Access | Önerilen |
| `OPENAI_API_KEY` | [platform.openai.com](https://platform.openai.com) | Hayır |

> **Not:** Censys yeni Platform API tek token kullanır (`censys_...`). Ayrı secret gerekmez.

## Mimari

```
AbuseIPDB (birincil) → IP listesi
        ↓
Shodan + Censys (zenginleştirme ve doğrulama)
        ↓
PostgreSQL + TimescaleDB
        ↓
FastAPI + WebSocket → React + Leaflet Harita
```

## Risk Skoru Modeli

| Bileşen | Ağırlık |
|---------|---------|
| AbuseIPDB güven skoru | %35 |
| Port kritikliği | %25 |
| Rapor hacmi / çeşitlilik | %20 |
| Çoklu kaynak doğrulaması | %15 |
| Bilinen zafiyet | %5 |

## Proje Yapısı

```
siteh/
├── backend/          # FastAPI, collectors, risk engine
├── frontend/         # React + Leaflet
├── data/cowrie/      # Honeypot log dizini (opsiyonel)
├── SOURCES.md        # Kaynakça
├── LICENSE           # MIT
└── docker-compose.yml
```

## Geliştirici

**Kağan**

## Kaynakça

Detaylı kaynak listesi için [SOURCES.md](SOURCES.md) dosyasına bakın.

## Lisans

MIT License — Copyright (c) 2026 Kağan. Detaylar için [LICENSE](LICENSE) dosyasına bakın.
