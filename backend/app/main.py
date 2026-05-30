from __future__ import annotations

import secrets
import time
from datetime import datetime
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.demo_guided import run_guided_stream

from app.config import settings
from app.models import (
    AgentInfo,
    CheckoutRequest,
    CheckoutResponse,
    RegisterAgentRequest,
    RegisterAgentResponse,
    RequestTokenRequest,
    RequestTokenResponse,
)
from app.crypto_utils import sign_payload
from app.services.agent_service import PolicyViolation, register_agent
from app.services.token_service import checkout, issue_ephemeral_token
from app.store import store

app = FastAPI(
    title="Agent-Auth API",
    description="Yapay zekâ ajanları için M2M ödeme yetkilendirme — demo API",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"status": "ok", "service": "agent-auth", "time": datetime.utcnow().isoformat()}


@app.post(f"{settings.api_prefix}/agents/register", response_model=RegisterAgentResponse)
def api_register_agent(req: RegisterAgentRequest):
    record, policy_id = register_agent(req)
    return RegisterAgentResponse(
        agent_id=record.agent_id,
        public_key=record.public_key,
        policy_id=policy_id,
        message="Ajan başarıyla kaydedildi.",
        private_key=record.private_key,
    )


@app.get(f"{settings.api_prefix}/agents/{{agent_id}}", response_model=AgentInfo)
def api_get_agent(agent_id: str):
    record = store.get_agent(agent_id)
    if not record:
        raise HTTPException(404, "Ajan bulunamadı")
    return AgentInfo(
        agent_id=record.agent_id,
        name=record.name,
        status=record.status,
        allowed_mcc=record.allowed_mcc,
        max_amount=record.max_amount,
        spent_amount=record.spent_amount,
        valid_until=record.valid_until,
    )


@app.post(f"{settings.api_prefix}/tokens/request", response_model=RequestTokenResponse)
def api_request_token(req: RequestTokenRequest):
    try:
        token, verification_ms = issue_ephemeral_token(req)
        return RequestTokenResponse(
            ephemeral_token=token.token_id,
            expires_at=token.expires_at,
            approved_amount=token.amount,
            verification_ms=verification_ms,
        )
    except PolicyViolation as e:
        raise HTTPException(400, str(e)) from e


@app.post(f"{settings.api_prefix}/checkout", response_model=CheckoutResponse)
def api_checkout(req: CheckoutRequest):
    try:
        tx = checkout(req.ephemeral_token, req.merchant_name, req.amount)
        return CheckoutResponse(
            transaction_id=tx["transaction_id"],
            status=tx["status"],
            amount=tx["amount"],
            merchant_name=tx["merchant_name"],
            processed_ms=tx["processed_ms"],
        )
    except PolicyViolation as e:
        raise HTTPException(400, str(e)) from e


@app.get(f"{settings.api_prefix}/events")
def api_events(limit: int = 50):
    return {"events": store.list_events(limit)}


@app.get(f"{settings.api_prefix}/transactions")
def api_transactions(limit: int = 20):
    return {"transactions": store.list_transactions(limit)}


@app.post(f"{settings.api_prefix}/demo/reset")
def api_demo_reset():
    store.agents.clear()
    store.tokens.clear()
    store.transactions.clear()
    store.events.clear()
    store.add_event("system", "Demo ortamı sıfırlandı")
    return {"ok": True}


@app.get(f"{settings.api_prefix}/demo/stream-travel")
async def api_demo_stream_travel():
    """SSE — jüri paneli: adım adım anlatım + gerçek API."""
    return StreamingResponse(
        run_guided_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.post(f"{settings.api_prefix}/demo/run-travel")
def api_demo_run_travel():
    """Jüri / yatırımcı demosu: seyahat ajanı uçtan uca akış."""
    store.add_event("demo_start", "Seyahat ajanı senaryosu başlatıldı")
    req = RegisterAgentRequest(
        name="Seyahat Optimizasyon Botu",
        description="Canlı demo",
        allowed_mcc=["4511", "7011"],
        max_amount=8000,
        valid_hours=48,
    )
    record, policy_id = register_agent(req)
    results = []
    steps = [
        ("4511", "Turkish Airlines", 3200.0, "İstanbul–Antalya uçuş"),
        ("7011", "Grand Plaza Hotel", 3250.0, "2 gece konaklama"),
    ]
    for mcc, merchant, amount, purpose in steps:
        nonce = secrets.token_hex(8)
        ts = int(time.time())
        payload = {
            "agent_id": record.agent_id,
            "amount": amount,
            "mcc": mcc,
            "merchant_name": merchant,
            "purpose": purpose,
            "timestamp": ts,
            "nonce": nonce,
        }
        signature = sign_payload(record.private_key, payload)
        token_req = RequestTokenRequest(**payload, signature=signature)
        token, verification_ms = issue_ephemeral_token(token_req)
        tx = checkout(token.token_id, merchant, amount)
        results.append(
            {
                "merchant": merchant,
                "amount": amount,
                "verification_ms": verification_ms,
                "transaction_id": tx["transaction_id"],
            }
        )
    store.add_event(
        "demo_complete",
        "Seyahat rezervasyonu tamamlandı — toplam 6.450 TRY",
        {"total": 6450, "agent_id": record.agent_id},
    )
    return {
        "agent_id": record.agent_id,
        "policy_id": policy_id,
        "steps": results,
        "total_spent": record.spent_amount,
    }


# Jüri paneli — npm gerekmez
_STATIC = Path(__file__).resolve().parents[1] / "static"
_DASHBOARD_DIST = Path(__file__).resolve().parents[2] / "dashboard" / "dist"

if _STATIC.is_dir():
    app.mount("/static", StaticFiles(directory=_STATIC), name="static")


def _html(name: str) -> FileResponse:
    path = _STATIC / name
    if not path.is_file():
        raise HTTPException(404, f"{name} bulunamadı")
    return FileResponse(path, media_type="text/html; charset=utf-8")


def _demo_page():
    return _html("juri.html")


@app.get("/")
def root_page():
    return _demo_page()


@app.get("/juri")
def spa_juri():
    return _demo_page()


@app.get("/juri/canli")
@app.get("/juri/kullanici")
@app.get("/juri/kod")
def spa_juri_legacy():
    return RedirectResponse(url="/juri", status_code=302)


if _DASHBOARD_DIST.is_dir() and (_DASHBOARD_DIST / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=_DASHBOARD_DIST / "assets"), name="assets")
