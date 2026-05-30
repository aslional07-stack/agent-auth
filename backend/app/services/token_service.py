import time
from datetime import datetime, timedelta

from app.config import settings
from app.crypto_utils import proof_hash, verify_signature
from app.models import RequestTokenRequest
from app.services.agent_service import PolicyViolation, validate_agent_for_token
from app.store import EphemeralToken, store


def issue_ephemeral_token(req: RequestTokenRequest) -> tuple[EphemeralToken, float]:
    started = time.perf_counter()
    agent = store.get_agent(req.agent_id)
    if not agent:
        raise PolicyViolation("Ajan bulunamadı")

    payload = {
        "agent_id": req.agent_id,
        "amount": req.amount,
        "mcc": req.mcc,
        "merchant_name": req.merchant_name,
        "purpose": req.purpose,
        "timestamp": req.timestamp,
        "nonce": req.nonce,
    }

    if abs(time.time() - req.timestamp) > 120:
        raise PolicyViolation("Zaman damgası geçersiz")

    if not verify_signature(agent.public_key, payload, req.signature):
        agent.failed_attempts += 1
        if agent.failed_attempts >= 3:
            store.suspend_agent(agent.agent_id)
            store.add_event("circuit_breaker", "Geçersiz imza — ajan askıya alındı", {"agent_id": agent.agent_id})
        raise PolicyViolation("Kriptografik imza doğrulanamadı")

    validate_agent_for_token(agent, req.amount, req.mcc)

    proof = proof_hash(req.agent_id, req.amount, req.mcc, req.nonce)
    expires_at = datetime.utcnow() + timedelta(seconds=settings.token_ttl_seconds)

    token = store.create_token(
        agent_id=req.agent_id,
        amount=req.amount,
        mcc=req.mcc,
        merchant_name=req.merchant_name,
        purpose=req.purpose,
        expires_at=expires_at,
    )

    verification_ms = (time.perf_counter() - started) * 1000

    store.add_event(
        "token_issued",
        f"Uçucu token üretildi ({verification_ms:.2f} ms)",
        {
            "agent_id": req.agent_id,
            "token_id": token.token_id,
            "amount": req.amount,
            "mcc": req.mcc,
            "proof": proof,
            "verification_ms": round(verification_ms, 2),
        },
    )
    return token, verification_ms


def checkout(token_id: str, merchant_name: str, amount: float) -> dict:
    started = time.perf_counter()
    token = store.get_token(token_id)
    if not token:
        raise PolicyViolation("Token bulunamadı")
    if token.used:
        raise PolicyViolation("Token zaten kullanıldı")
    if datetime.utcnow() > token.expires_at:
        raise PolicyViolation("Token süresi doldu")
    if abs(token.amount - amount) > 0.01:
        raise PolicyViolation("Tutar token ile uyuşmuyor")

    agent = store.get_agent(token.agent_id)
    if not agent:
        raise PolicyViolation("Ajan bulunamadı")

    validate_agent_for_token(agent, amount, token.mcc)
    agent.spent_amount += amount
    store.mark_token_used(token_id)

    processed_ms = (time.perf_counter() - started) * 1000
    tx = {
        "transaction_id": f"tx_{token_id[-8:]}",
        "agent_id": token.agent_id,
        "amount": amount,
        "merchant_name": merchant_name,
        "mcc": token.mcc,
        "status": "approved",
        "processed_ms": round(processed_ms, 2),
        "timestamp": datetime.utcnow().isoformat() + "Z",
    }
    store.add_transaction(tx)
    store.add_event(
        "checkout_approved",
        f"Ödeme onaylandı — {merchant_name} ({processed_ms:.2f} ms)",
        tx,
    )
    return tx
