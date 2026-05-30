"""Jüri demonstrasyonu — adım adım anlatım + gerçek API çağrıları."""

from __future__ import annotations

import asyncio
import json
import secrets
import time
from typing import Any, AsyncGenerator, Dict, List

from app.crypto_utils import sign_payload
from app.models import RegisterAgentRequest, RequestTokenRequest
from app.services.agent_service import register_agent
from app.services.token_service import checkout, issue_ephemeral_token
from app.store import store

# Her adım: jüriye Türkçe anlatım, kullanıcı ekranı, kod paneli, mimari diyagram
SCENARIO_META = [
    {
        "id": "intro",
        "title": "Senaryo başlıyor",
        "narration": (
            "Kullanıcı Ayşe, seyahat yapay zekâ botuna yetki veriyor. "
            "Bot internette uçuş ve otel arayacak; banka kartı bloke olmadan, "
            "sadece tanımlanan kurallar içinde ödeme yapacak."
        ),
        "user_screen": "idle",
        "diagram": {"active": []},
        "delay": 2.0,
    },
    {
        "id": "register",
        "title": "Adım 1 — Ajan kaydı ve politika",
        "narration": (
            "Mobil bankacılıkta Ayşe, bota en fazla 8.000 TL ve yalnızca "
            "havayolu (4511) ile otel (7011) kategorilerinde harcama izni tanımlıyor. "
            "Telefonun güvenli çipi (Secure Enclave) ajana özel dijital anahtar üretir."
        ),
        "user_screen": "register",
        "code": {
            "file": "agent_service.py",
            "title": "Banka — Ajan kaydı",
            "lines": [
                {"n": 12, "t": "def register_agent(req):", "hl": False},
                {"n": 13, "t": "    priv, pub = generate_keypair()  # Ed25519", "hl": True},
                {"n": 14, "t": "    record = store.create_agent(...)", "hl": True},
                {"n": 15, "t": "    # Politika: MCC [4511, 7011], max 8000 TL", "hl": True},
            ],
        },
        "diagram": {"active": ["mobile", "bank"]},
        "api": "POST /api/v1/agents/register",
        "delay": 2.5,
    },
    {
        "id": "agent_search",
        "title": "Adım 2 — Ajan fiyat tarıyor",
        "narration": (
            "Seyahat botu (LLM ajanı) onlarca siteyi tarar; en uygun uçuşu bulur. "
            "Henüz ödeme yok — sadece karar verme aşaması. Kart bilgisi hiçbir zaman ajana verilmez."
        ),
        "user_screen": "agent_working",
        "code": {
            "file": "demo_agent.py",
            "title": "Yapay zekâ ajanı — Fiyat optimizasyonu",
            "lines": [
                {"n": 41, "t": "# CrewAI / LangChain ajan döngüsü", "hl": False},
                {"n": 42, "t": 'merchants = scan_web("uçuş İstanbul Antalya")', "hl": True},
                {"n": 43, "t": 'best = optimize_price(merchants)  # 3200 TRY', "hl": True},
                {"n": 44, "t": "# Ödeme için bankaya imzalı istek hazırlanır", "hl": False},
            ],
        },
        "diagram": {"active": ["agent", "merchant"]},
        "delay": 2.0,
    },
    {
        "id": "flight_sign",
        "title": "Adım 3 — Kriptografik imza (uçuş)",
        "narration": (
            "Ajan, harcama talebini özel anahtarla imzalar. Banka kart numarasını görmez; "
            "yalnızca imzanın geçerli olduğunu ve politikanın uyduğunu doğrular."
        ),
        "user_screen": "agent_signing",
        "code": {
            "file": "crypto_utils.py",
            "title": "Kriptografi — Dijital imza",
            "lines": [
                {"n": 37, "t": "def sign_payload(private_key, payload):", "hl": False},
                {"n": 38, "t": "    body = json.dumps(payload, sort_keys=True)", "hl": True},
                {"n": 39, "t": "    return ed25519_sign(private_key, body)", "hl": True},
                {"n": 40, "t": "# payload: tutar, MCC, zaman, nonce — kart YOK", "hl": True},
            ],
        },
        "diagram": {"active": ["agent", "bank"]},
        "api": "POST /api/v1/tokens/request",
        "delay": 2.0,
    },
    {
        "id": "flight_token",
        "title": "Adım 4 — Geçici ödeme jetonu (uçuş)",
        "narration": (
            "Banka ana kart limitini açmaz; 10 dakika geçerli, sadece havayolu kategorisine "
            "kilitli geçici bir jeton üretir. Bellekte (Redis) tutulur; süre dolunca silinir."
        ),
        "user_screen": "token_issued",
        "code": {
            "file": "token_service.py",
            "title": "Banka — Uçucu token motoru",
            "lines": [
                {"n": 42, "t": "token = store.create_token(", "hl": True},
                {"n": 43, "t": "    amount=3200, mcc='4511', ttl=600)", "hl": True},
                {"n": 51, "t": f"verification_ms = measure_verify(signature)  # <5ms hedef", "hl": True},
            ],
        },
        "diagram": {"active": ["bank", "redis"]},
        "delay": 2.0,
    },
    {
        "id": "flight_pay",
        "title": "Adım 5 — Uçuş ödemesi onaylandı",
        "narration": (
            "POS / ödeme geçidi jetonu bankaya iletir. Risk motoru işlemi "
            "«doğrulanmış ajan akışı» olarak işler; fraud filtresi kartı bloke etmez."
        ),
        "user_screen": "payment_ok",
        "payment": {"merchant": "Turkish Airlines", "amount": 3200, "mcc": "4511"},
        "code": {
            "file": "token_service.py",
            "title": "Banka — Checkout doğrulama",
            "lines": [
                {"n": 68, "t": "def checkout(token_id, merchant, amount):", "hl": False},
                {"n": 84, "t": "    validate_agent_for_token(agent, amount, mcc)", "hl": True},
                {"n": 86, "t": "    agent.spent_amount += amount", "hl": True},
                {"n": 100, "t": '    return {"status": "approved", ...}', "hl": True},
            ],
        },
        "diagram": {"active": ["merchant", "bank", "mobile"]},
        "api": "POST /api/v1/checkout",
        "delay": 2.0,
    },
    {
        "id": "hotel_flow",
        "title": "Adım 6 — Otel (aynı güvenli akış)",
        "narration": (
            "Aynı ajan otel için tekrar imza atar, yeni geçici jeton alır ve ödemeyi tamamlar. "
            "Toplam harcama 6.450 TL — 8.000 TL tavanının altında."
        ),
        "user_screen": "payment_ok",
        "payment": {"merchant": "Grand Plaza Hotel", "amount": 3250, "mcc": "7011"},
        "diagram": {"active": ["agent", "bank", "merchant", "mobile"]},
        "delay": 2.5,
    },
    {
        "id": "complete",
        "title": "Tamamlandı",
        "narration": (
            "Kullanıcı tek bildirim alır: bot, tanımlı kurallar içinde rezervasyonu tamamladı. "
            "Bu demo gerçek API üzerinden çalıştı; slayt simülasyonu değildir."
        ),
        "user_screen": "complete",
        "diagram": {"active": ["mobile", "agent", "bank", "merchant", "redis"]},
        "delay": 3.0,
    },
]


async def run_guided_stream() -> AsyncGenerator[str, None]:
    """SSE: her adımda anlatım + ardından gerçek API işlemi."""
    store.agents.clear()
    store.tokens.clear()
    store.transactions.clear()
    store.events.clear()
    store.add_event("demo_start", "Jüri demonstrasyonu başladı")

    record = None
    policy_id = None
    flight_token = None

    for meta in SCENARIO_META:
        payload: Dict[str, Any] = {"type": "step", **meta}
        yield f"data: {json.dumps(payload, ensure_ascii=False)}\n\n"
        await asyncio.sleep(meta.get("delay", 1.5) * 0.4)

        step_id = meta["id"]
        result: Dict[str, Any] = {"type": "result", "step_id": step_id}

        try:
            if step_id == "register":
                req = RegisterAgentRequest(
                    name="Seyahat Optimizasyon Botu",
                    description="Jüri canlı demo",
                    allowed_mcc=["4511", "7011"],
                    max_amount=8000,
                    valid_hours=48,
                )
                record, policy_id = register_agent(req)
                result["data"] = {
                    "agent_id": record.agent_id,
                    "policy_id": policy_id,
                    "public_key": record.public_key[:24] + "...",
                }

            elif step_id == "flight_sign" and record:
                nonce = secrets.token_hex(8)
                ts = int(time.time())
                pl = {
                    "agent_id": record.agent_id,
                    "amount": 3200.0,
                    "mcc": "4511",
                    "merchant_name": "Turkish Airlines",
                    "purpose": "İstanbul–Antalya uçuş",
                    "timestamp": ts,
                    "nonce": nonce,
                }
                sig = sign_payload(record.private_key, pl)
                result["data"] = {"signature_preview": sig[:32] + "...", "payload": pl}

            elif step_id == "flight_token" and record:
                nonce = secrets.token_hex(8)
                ts = int(time.time())
                pl = {
                    "agent_id": record.agent_id,
                    "amount": 3200.0,
                    "mcc": "4511",
                    "merchant_name": "Turkish Airlines",
                    "purpose": "İstanbul–Antalya uçuş",
                    "timestamp": ts,
                    "nonce": nonce,
                }
                sig = sign_payload(record.private_key, pl)
                tok_req = RequestTokenRequest(**pl, signature=sig)
                token, vms = issue_ephemeral_token(tok_req)
                flight_token = token.token_id
                result["data"] = {
                    "ephemeral_token": token.token_id,
                    "verification_ms": round(vms, 2),
                    "expires_in_sec": 600,
                }

            elif step_id == "flight_pay" and flight_token:
                tx = checkout(flight_token, "Turkish Airlines", 3200.0)
                result["data"] = tx

            elif step_id == "hotel_flow" and record:
                nonce = secrets.token_hex(8)
                ts = int(time.time())
                pl = {
                    "agent_id": record.agent_id,
                    "amount": 3250.0,
                    "mcc": "7011",
                    "merchant_name": "Grand Plaza Hotel",
                    "purpose": "2 gece konaklama",
                    "timestamp": ts,
                    "nonce": nonce,
                }
                sig = sign_payload(record.private_key, pl)
                tok_req = RequestTokenRequest(**pl, signature=sig)
                token, vms = issue_ephemeral_token(tok_req)
                tx = checkout(token.token_id, "Grand Plaza Hotel", 3250.0)
                result["data"] = {
                    "hotel_token_ms": round(vms, 2),
                    "transaction": tx,
                    "total_spent": record.spent_amount,
                }

            elif step_id == "complete" and record:
                store.add_event(
                    "demo_complete",
                    "Seyahat rezervasyonu tamamlandı — toplam 6.450 TRY",
                    {"total": record.spent_amount},
                )
                result["data"] = {
                    "total_spent": record.spent_amount,
                    "agent_id": record.agent_id,
                }

            else:
                result["data"] = {"info": "anlatım adımı"}

        except Exception as e:
            result["error"] = str(e)

        yield f"data: {json.dumps(result, ensure_ascii=False)}\n\n"
        await asyncio.sleep(meta.get("delay", 1.5) * 0.6)

    yield f"data: {json.dumps({'type': 'done'})}\n\n"
