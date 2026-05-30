# Agent-Auth — Pitch Deck (12 slayt)

> PowerPoint / Canva / Gamma'ya kopyalayın. Her başlık = 1 slayt.

---

## Slayt 1 — Kapak

**Agent-Auth**  
*AI ajanları için bankacılık-grade ödeme yetkilendirme protokolü*

[Adınız] · [Tarih] · [İletişim]

---

## Slayt 2 — Problem

- İnternet harcamalarının önemli kısmı artık **otonom AI ajanları** tarafından yönlendiriliyor.
- Bankalar **insan onayına** (3D Secure, SMS, biyometri) göre tasarlandı.
- Meşru ajanlar saniyede çok işlem yapınca **fraud sanılıp kart bloke** oluyor.
- Ajanlara **bağlama duyarlı, geçici limit** veren standart yok.

**Sonuç:** Ajan ekonomisi büyüyor; ödeme altyapısı geride kalıyor.

---

## Slayt 3 — Çözüm

**Agent-Auth:** Ajanı “tehdit” değil, **doğrulanmış finansal aktör** olarak tanıyan katman.

1. Kullanıcı mobilde ajana **politika** tanımlar (MCC, tutar, süre).
2. Ajan **Ed25519 imzalı** istek gönderir (kart verisi taşınmaz).
3. Banka **geçici token** üretir (ör. 10 dk, kategori kısıtlı).
4. Ödeme **doğrulanmış ajan hattından** geçer; yanlış fraud blokajı azalır.

---

## Slayt 4 — Nasıl çalışır (demo)

[Ekran görüntüsü: Dashboard — Canlı Demo]

- Tek tık: seyahat ajanı uçuş + otel öder.
- Olay günlüğünde: kayıt → token → checkout (ms cinsinden).

**Canlı:** `http://localhost:5173`

---

## Slayt 5 — Pazar

| Segment | İhtiyaç |
|---------|---------|
| **B2C** | Kişisel asistanlar (seyahat, fatura, abonelik) |
| **B2B** | Tedarik, lojistik, programatik reklam ajanları |
| **Platform** | OpenAI / Anthropic tarzı “agentic commerce” entegrasyonu |

İlk odak: **Türkiye — dijital bankacılık müşterisi + pilot banka/ödeme kuruluşu.**

---

## Slayt 6 — Rekabet

| | Geleneksel banka | Sanal kart / fintech | Agent-Auth |
|--|------------------|----------------------|------------|
| İnsan onayı | Zorunlu | Çoğunlukla zorunlu | Politika + kripto |
| Dinamik limit | Manuel | Statik | Göreve özel, TTL |
| Ajan kimliği | Yok | Yok | İmzalı M2M |

Detay: `docs/COMPETITIVE-ANALYSIS.md`

---

## Slayt 7 — İş modeli

**Faz 1 (pilot):** Kurulum + yıllık platform ücreti (banka / ödeme kuruluşu).

**Faz 2:**  
- Doğrulanan işlem başına mikro ücret (B2B AI platformları)  
- Premium çoklu ajan paketi (B2C)  
- Merchant “otonom checkout” primi (opsiyonel)

---

## Slayt 8 — Regülasyon & güvenlik

- Hassas kart verisi ajana **verilmez**; imza + kanıt modeli.
- Kullanıcı politikası = **şartlı irade / vekalet** çerçevesi (hukuk ortağı ile).
- Circuit breaker: anomali → ajan askıya alınır, insan onayı.
- KVKK: minimum veri, kanıt odaklı akış.

---

## Slayt 9 — Teknoloji & yol haritası

| Faz | İçerik |
|-----|--------|
| **MVP (şimdi)** | FastAPI, Ed25519, ephemeral token, demo dashboard |
| **Pilot** | Banka sandbox, mobil SDK |
| **Ölçek** | zk-SNARK, Flink, ISO 20022 `<AgtInf>`, Redis cluster |

---

## Slayt 10 — Traction / kanıt

- Çalışan **PoC** ve API (`/docs`)
- Canlı demo senaryosu: seyahat botu, 6.450 TRY, MCC 4511/7011
- [Varsa ekleyin: TEKNOFEST, mentorluk, LOI, pilot görüşmesi]

---

## Slayt 11 — Ekip & ihtiyaç

- [Sizin rolünüz]
- İhtiyaç: **pilot banka/ödeme ortağı**, güvenlik denetimi, hukuk danışmanı

**Bu turda istenen:** [Ödül / pre-seed miktarı / 6 aylık pilot]

---

## Slayt 12 — Kapanış

> *“AI ajanları ödeme yaparken kartlar kilitlenmesin — bankalar onları tanısın.”*

**Agent-Auth** · Demo · [email] · [GitHub/repo]

---

### Sunum ipuçları

1. İlk 30 sn: problem + 1 cümle çözüm.  
2. 60–90 sn: **Canlı Demo Başlat** (dashboard).  
3. “Dünyanın ilk” demeyin; “entegre protokol + pilot hazır PoC” deyin.  
4. Soru gelirse: Visa Trusted Agent / sanal kart farkı → `COMPETITIVE-ANALYSIS.md`.
