# Rekabet analizi ve konumlandırma

## Özet cümle (pitch’te kullanın)

> **“Sanal kartlar limiti statik verir; açık bankacılık her işlemde insanı çağırır. Agent-Auth, ajana politika + kriptografik kimlik + geçici token veren banka entegrasyon katmanıdır.”**

## Karşılaştırma tablosu

| Oyuncu / yaklaşım | Ne sunuyor | Ajan ekonomisindeki boşluk |
|-------------------|------------|----------------------------|
| Geleneksel banka + 3DS | İnsan onayı | Yüksek frekanslı meşru ajan → fraud blokajı |
| Sanal kart (Lithic, Privacy, banka VCC) | Statik limit, manuel kurulum | Dinamik görev / MCC / TTL yok |
| PSD2 / açık bankacılık PIS | Ödeme emri, çoğunlukla SCA | 7/24 otonomi yok |
| Visa Trusted Agent Protocol | Kart ağı seviyesi agentic ödeme yönü | Banka core + TR regülasyon entegrasyonu ayrı iş |
| Mastercard agentic payments | Benzer | Pilot ve yerel uyum süreci |
| Stripe Issuing / agent checkout | Platform odaklı | Banka markası / BDDK pilotu farklı kanal |

## Agent-Auth konumu

```
                    İnsan onayı
                         ↑
    Geleneksel banka ────┼──── Açık bankacılık + SCA
                         │
    ←────────────────────┼────────────────────→
    Statik limit         │         Dinamik / ajan-native
                         │
         Sanal kart ─────┼──── ★ Agent-Auth
                         │
                         ↓
                    Tam otonomi + politika + crypto
```

## Savunulabilir farklar (ürün)

1. **Politika motoru:** MCC, tutar, süre, görev UUID — tek API.
2. **M2M handshake:** Ed25519 (MVP) → zk-SNARK (faz 2) yol haritası.
3. **Banka risk motoru entegrasyonu:** “Verified agent” bayrağı (ISO 20022 `<AgtInf>` hedefi).
4. **Circuit breaker:** Prompt injection / anomali → askıya alma.

## İddialardan kaçının

- ❌ “Dünyanın ilk protokolü”
- ✅ “Türkiye pilotuna hazır entegre PoC”
- ✅ “Banka fraud yanlış pozitiflerini azaltan ajan yetkilendirme katmanı”
