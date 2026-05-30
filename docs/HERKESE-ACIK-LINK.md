# Herkese açık link

## Kalıcı (önerilen) — terminal gerekmez

Bkz. **[DEPLOY-KALICI.md](DEPLOY-KALICI.md)** — Render.com’a bir kez deploy edin.

Paylaşım linki:

```
https://SIZIN-SERVIS.onrender.com/juri
```

---

## Geçici (sadece sunum günü) — bilgisayar açık kalmalı

```bash
./scripts/start-demo.sh
# başka terminal:
ngrok http 8000
```

Link: `https://XXXX.ngrok-free.app/juri`

Sunum bitince ngrok linki ölür. Kalıcı çözüm için Render kullanın.
