/** Jüri ve ziyaretçiler için Türkçe arayüz metinleri */

export const tr = {
  title: "Agent-Auth",
  subtitle: "Yapay zekâ ajanları için güvenli ödeme yetkilendirme",
  subtitleJury: "Canlı sistem gösterimi — makineler arası (M2M) ödeme",

  apiConnected: "Sunucu bağlı ✓",
  apiDisconnected: "Sunucu kapalı — yönetici backend'i başlatmalı",
  apiChecking: "Bağlantı kontrol ediliyor…",

  btnRefresh: "Yenile",
  btnDemo: "Canlı Demo Başlat",
  btnDemoJury: "▶ Canlı Demoyu Çalıştır",
  btnRunning: "İşlem yapılıyor…",

  metricVerification: "Kimlik doğrulama süresi (ort.)",
  metricTotal: "Toplam harcama",
  metricAgent: "Ajan numarası",

  panelFlow: "İşlem adımları",
  panelLog: "Sistem günlüğü (ne oldu, sırayla)",

  steps: [
    "1. Kullanıcı: Ajanı kaydet ve harcama kurallarını belirle",
    "2. Yapay zekâ ajanı: Fiyat bulur, dijital imza ile bankaya istek gönderir",
    "3. Banka: Geçici ödeme izni (jeton) üretir, kategori ve limit kontrolü",
    "4. Ödeme: İşlem onaylanır, kart bloke edilmez",
  ],

  successBanner: (amount: number) =>
    `Yapay zekâ ajanınız, belirlediğiniz kurallar içinde ${amount.toLocaleString("tr-TR")} TL'lik seyahat rezervasyonunu güvenle tamamladı.`,

  juryHelpTitle: "Jüri için kısa açıklama",
  juryHelpLines: [
    "Bu ekran gerçek bir yazılım demosudur; slayt değildir.",
    "Butona basınca seyahat botu uçuş + otel ödemesini simüle eder.",
    "Sağdaki günlükte her adım ve süre (milisaniye) görünür.",
    "Kart numarası ajana verilmez; sadece imza ve geçici izin kullanılır.",
  ],

  errorApiDown: "Sunucuya ulaşılamıyor. Demo şu an çalışmıyor.",
  errorDemo: "Demo tamamlanamadı. Sayfayı yenileyip tekrar deneyin.",
};

/** Teknik olay kodları → jürinin okuyacağı Türkçe başlık */
export const olayBasligi: Record<string, string> = {
  system: "Sistem",
  demo_start: "Demo başladı",
  demo_complete: "Demo tamamlandı",
  agent_registered: "Ajan kaydı",
  token_issued: "Geçici ödeme izni verildi",
  checkout_approved: "Ödeme onaylandı",
  circuit_breaker: "Güvenlik: ajan durduruldu",
};
