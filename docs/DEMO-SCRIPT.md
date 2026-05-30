# Agent-Auth — 90 saniyelik canlı demo senaryosu

## Hazırlık (sunumdan 5 dk önce)

```bash
# Terminal 1
cd backend && source .venv/bin/activate && uvicorn app.main:app --port 8000

# Terminal 2
cd dashboard && npm run dev
```

Tarayıcıda **http://localhost:5173** açık kalsın. Sekmeyi büyütün.

---

## Senaryo metni (Türkçe)

### 0:00–0:20 — Problem

> “Bugün bir seyahat botuna ‘en ucuz uçuşu bul ve al’ diyorsunuz. Bot 10 siteyi tarayıp işlem başlatıyor — banka bunu saldırı sanıp kartınızı kilitliyor. Agent-Auth bu boşluğu kapatıyor.”

### 0:20–0:35 — Çözüm (1 cümle)

> “Kullanıcı kuralları bir kez tanımlıyor; ajan kriptografik imzayla bankadan geçici, kategoriye kilitli token alıyor; ödeme meşru ajan hattından geçiyor.”

### 0:35–1:15 — Canlı demo

1. **“Canlı Demo Başlat”** butonuna bas.
2. Sol panelde akış adımlarının tamamlandığını göster.
3. Sağ panelde sırayı oku:
   - `agent_registered`
   - `token_issued` (ms süresi)
   - `checkout_approved`
   - `demo_complete`
4. Metrikler: **~X ms doğrulama**, **6450 TRY**, ajan ID.

> “Gördüğünüz gibi kullanıcı uyurken bot, sadece havayolu ve otel kategorilerinde, 8000 TL tavanı içinde 6450 TL harcadı — kart bloke olmadı.”

### 1:15–1:30 — Kapanış

> “Bu MVP; pilot aşamada banka sandbox ve mobil SDK. Sorularınızı alayım.”

---

## Yedek plan (ağ koparsa)

Önceden kaydedilmiş ekran videosu veya:

```bash
curl -X POST http://127.0.0.1:8000/api/v1/demo/run-travel | python3 -m json.tool
```

---

## Sık sorulan sorular — kısa cevaplar

| Soru | Cevap |
|------|--------|
| Kart numarası ajana gidiyor mu? | Hayır; imza + geçici token. |
| Visa/Mastercard ne yapıyor? | Agentic payment yönünde standartlar var; biz banka entegrasyonu + politika katmanıyız. |
| Regülasyon? | Kullanıcı politikası vekalet çerçevesi; KVKK için minimum veri. |
| Blockchain? | Hayır; düşük gecikme, bellek içi token (MVP). |
