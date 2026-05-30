# Agent-Auth

**Yapay zekâ ajanları için güvenli ödeme yetkilendirme protokolü** — bankaların fraud motorlarına takılmadan, kriptografik kimlik ve geçici limitlerle M2M (makineler arası) harcama.

## Hızlı başlangıç (demo)

### 1. Backend

```bash
Python **3.10+** önerilir (3.9 ile `from __future__ import annotations` desteklenir).

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 2. Dashboard

```bash
cd dashboard
npm install
npm run dev
```

Tarayıcı: **http://localhost:5173** → **Canlı Demo Başlat**

**Canlı demo (tek sayfa):** http://localhost:8000/juri  

**Kalıcı herkese açık link (terminal kapalı):** [docs/DEPLOY-KALICI.md](docs/DEPLOY-KALICI.md) — Render.com’a bir kez deploy

### 3. API dokümantasyonu

http://127.0.0.1:8000/docs

## Ürün paketi

| Dosya | Açıklama |
|-------|----------|
| [docs/PITCH-DECK.md](docs/PITCH-DECK.md) | 12 slaytlık sunum metni (TR) |
| [docs/EXECUTIVE-SUMMARY-TR.md](docs/EXECUTIVE-SUMMARY-TR.md) | 1 sayfa özet |
| [docs/EXECUTIVE-SUMMARY-EN.md](docs/EXECUTIVE-SUMMARY-EN.md) | 1 page summary (EN) |
| [docs/DEMO-SCRIPT.md](docs/DEMO-SCRIPT.md) | 90 saniyelik canlı demo senaryosu |
| [docs/COMPETITIVE-ANALYSIS.md](docs/COMPETITIVE-ANALYSIS.md) | Rakip tablosu ve konumlandırma |
| [docs/PRODUCT-ROADMAP.md](docs/PRODUCT-ROADMAP.md) | MVP → pilot → lisans yol haritası |

## Mimari (MVP)

```
Mobil / Dashboard  →  FastAPI (Agent-Auth)  →  Ephemeral Token + Ed25519
                              ↓
                        In-Memory Store (Redis-ready)
```

**Faz 2:** zk-SNARK kanıtı, Apache Flink circuit breaker, ISO 20022 `<AgtInf>` genişletmesi.

## Lisans

Prototip / yarışma ve pilot sunumları için. Ticari kullanım öncesi regülasyon ve güvenlik denetimi gerekir.
