# Kalıcı herkese açık link (terminal kapalıyken de çalışır)

Bilgisayarınız kapalı olsa bile demo açık kalsın istiyorsanız projeyi **Render.com** (ücretsiz) üzerine yükleyin. Tek link:

```
https://SIZIN-SERVIS.onrender.com/juri
```

---

## Adım 1 — GitHub’a yükle (5 dk)

Terminalde **bir kez**:

```bash
cd /Users/asli/Desktop/agent-auth
git add .
git commit -m "Agent-Auth canlı demo sitesi"
```

GitHub’da yeni repo oluşturun (ör. `agent-auth`), sonra:

```bash
git remote add origin https://github.com/KULLANICI_ADINIZ/agent-auth.git
git branch -M main
git push -u origin main
```

---

## Adım 2 — Render’da yayınla (5 dk)

1. https://render.com → **Sign Up** (GitHub ile giriş en kolay)
2. **New +** → **Blueprint** veya **Web Service**
3. GitHub repo `agent-auth` seçin
4. Render `render.yaml` dosyasını otomatik okur; okumazsa:
   - **Build:** `pip install -r backend/requirements.txt`
   - **Start:** `cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Health check:** `/health`
5. **Create Web Service** → 3–5 dk bekleyin

Deploy bitince adres örneği:

**`https://agent-auth-demo.onrender.com`**

---

## Adım 3 — Paylaşılacak link

| Kim | Link |
|-----|------|
| Jüri / herkes | `https://agent-auth-demo.onrender.com/juri` |
| Teknik | `https://agent-auth-demo.onrender.com/docs` |

Bu linki rapora, slayta, TEKNOFEST başvurusuna yazın.

---

## Önemli notlar

**Ücretsiz plan:** 15 dk kullanılmazsa uyur; ilk tıklamada 30–60 sn açılabilir. Sunumdan 2 dk önce linki bir kez açın.

**Terminal gerekmez** — deploy sonrası bilgisayarınızı kapatabilirsiniz.

**Tek sayfa** — Kullanıcı + kod + mimari + anlatım hepsi `/juri` adresinde.

---

## Sorun giderme

| Sorun | Çözüm |
|--------|--------|
| Deploy failed | Render loglarında `pip install` hatası var mı bakın |
| 502 / açılmıyor | 1 dk bekleyip yenileyin (soğuk başlangıç) |
| Demo butonu çalışmıyor | `/health` açılıyor mu kontrol edin |

---

## Alternatif: Railway / Fly.io

`Dockerfile` repoda hazır; Railway’de “Deploy from GitHub” + Dockerfile seçilebilir.
