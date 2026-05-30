# Agent-Auth — Yönetici Özeti (1 sayfa)

## Ne?

**Agent-Auth**, yapay zekâ ajanlarının bankacılık ve ödeme sistemlerinde **insan OTP’si olmadan**, güvenli ve regülasyon dostu harcama yapmasını sağlayan **M2M (makineler arası) yetkilendirme protokolüdür**.

## Problem

Bankacılık altyapısı insan onayına göre kuruludur. Otonom ajanlar çok sayıda meşru mikro işlem yaptığında fraud motorları devreye girer; kartlar bloke olur, ticaret durur. Statik sanal kartlar ve klasik açık bankacılık API’leri ajanların **7/24, bağlama duyarlı** çalışma modeline uygun değildir.

## Çözüm

1. Kullanıcı, mobil kanaldan ajana **politika** tanımlar (tutar üst sınırı, MCC kategorileri, süre).
2. Ajan, **kriptografik imza** ile token talep eder; kart bilgisi taşınmaz.
3. Sistem, göreve özel **geçici ödeme token’ı** (TTL, kategori kısıtlı) üretir.
4. İşlem, “doğrulanmış ajan” hattından geçer; gereksiz fraud blokajı azalır.

## Ürün durumu

- **Çalışan MVP:** REST API + canlı demo paneli (`/Users/asli/Desktop/agent-auth`)
- **Demo senaryosu:** Seyahat ajanı — havayolu + otel, toplam 6.450 TRY
- **Faz 2:** zk-SNARK, stream processing, ISO 20022 genişletmesi

## İş modeli

Pilot banka / ödeme kuruluşu ile **platform lisansı**; sonrasında işlem bazlı B2B API ücreti ve premium çoklu ajan aboneliği.

## Fark

Rakipler ajanları çoğunlukla “bot/tehdit” görür; Agent-Auth onları **politika ve kriptografi ile sınırlandırılmış meşru aktör** olarak konumlandırır.

## İletişim

[Ad Soyad] · [E-posta] · [Telefon / LinkedIn]
