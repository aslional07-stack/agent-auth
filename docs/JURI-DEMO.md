# Jüriye “çalışıyor” gösterme rehberi

Jüri **slayt değil, canlı sistem** görmek ister. En güçlü kanıt: tek tıkla uçtan uca ödeme akışı + milisaniye süreleri + olay günlüğü.

---

## Sunumdan önce (30 dk)

### 1. Bilgisayarı hazırla

- Laptop **şarjda**, uyku modu kapalı.
- Wi‑Fi: mümkünse **telefon hotspot** (salon Wi‑Fi bazen port engeller).
- Tarayıcı: sadece demo sekmesi; bildirimler kapalı.
- **Tam ekran (F11)** veya jüri modu: `http://localhost:5173/?jury=1`

### 2. İki terminali aç

```bash
# Terminal 1 — API (arka planda çalışır)
cd /Users/asli/Desktop/agent-auth/backend
source .venv/bin/activate
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

```bash
# Terminal 2 — Panel
cd /Users/asli/Desktop/agent-auth/dashboard
npm run dev
```

### 3. Hazırlık testi (mutlaka)

```bash
cd /Users/asli/Desktop/agent-auth
./scripts/jury-prep.sh
```

Çıktıda `OK` görürsen jüri günü aynı adımlarla gidebilirsin.

### 4. Yedek (internet / projeör bozulursa)

- **2 dakikalık ekran kaydı** (aynı “Canlı Demo Başlat” akışı).
- USB’de kayıt + bu klasörün kısa özeti (`EXECUTIVE-SUMMARY-TR.pdf`).

---

## Jüri önünde (90 saniye)

| Süre | Ne yap | Ne söyle |
|------|--------|----------|
| 0–20 sn | Slayt veya sözlü | “Meşru AI ajanı çok işlem yapınca banka kartı bloke ediyor.” |
| 20–35 sn | Ekrana geç | “Biz ajana politika + imza veriyoruz; banka geçici token üretiyor.” |
| 35–70 sn | **Canlı Demo Başlat** | Sessizce izlet; sonra: “Uçuş 3200, otel 3250 — toplam 6450 TL, MCC kilitli.” |
| 70–90 sn | Sağ paneli işaret et | “`token_issued` altında doğrulama ms; `checkout_approved` onay. Simülasyon değil, API.” |

### Jüriye özellikle göster

1. **Üst metrikler:** doğrulama ms, **6450 TRY**, ajan ID.
2. **Sol akış:** 4 adımın yeşillenmesi.
3. **Sağ günlük sırası:**
   - `agent_registered`
   - `token_issued` (… ms)
   - `checkout_approved` (×2)
   - `demo_complete`

### İsteğe bağlı “teknik kanıt” (soru gelirse)

Tarayıcıda yeni sekme: **http://127.0.0.1:8000/docs** → `POST /api/v1/demo/run-travel` → **Try it out** → Execute.

---

## Jüri modu

Büyük yazı, bağlantı durumu, sade arayüz:

**http://localhost:8000/?jury=1** veya **http://localhost:8000/juri**  
(Herkese açık link: `docs/HERKESE-ACIK-LINK.md`)

---

## Sık sorunlar

| Sorun | Çözüm |
|--------|--------|
| “Demo başarısız” | Terminal 1’de API çalışıyor mu? `curl http://127.0.0.1:8000/health` |
| Panel boş | `npm run dev` çalışıyor mu? Port 5173 |
| Port meşgul | `lsof -i :8000` → eski uvicorn’u kapat |
| Projeksiyon küçük | `?jury=1` + F11 tam ekran |

---

## Tek cümlelik kapanış

> “Az önce gördüğünüz akış canlı API’den geçti; raporumuzdaki mimarinin çalışan prototipi bu panel.”
