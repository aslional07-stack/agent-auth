from datetime import datetime, timedelta

from app.crypto_utils import generate_keypair
from app.models import AgentStatus, RegisterAgentRequest
from app.store import AgentRecord, store


class PolicyViolation(Exception):
    pass


def register_agent(req: RegisterAgentRequest) -> tuple[AgentRecord, str]:
    priv, pub = generate_keypair()
    record = store.create_agent(
        name=req.name,
        description=req.description,
        allowed_mcc=req.allowed_mcc,
        max_amount=req.max_amount,
        valid_until=datetime.utcnow() + timedelta(hours=req.valid_hours),
        keypair=(priv, pub),
    )
    policy_id = f"pol_{record.agent_id[-8:]}"
    store.add_event(
        "agent_registered",
        f"Ajan kaydedildi: {record.name}",
        {"agent_id": record.agent_id, "max_amount": record.max_amount, "mcc": record.allowed_mcc},
    )
    return record, policy_id


def validate_agent_for_token(agent: AgentRecord, amount: float, mcc: str) -> None:
    if agent.status != AgentStatus.ACTIVE:
        raise PolicyViolation("Ajan askıya alındı (circuit breaker)")
    if datetime.utcnow() > agent.valid_until:
        raise PolicyViolation("Ajan yetki süresi doldu")
    if mcc not in agent.allowed_mcc:
        agent.failed_attempts += 1
        if agent.failed_attempts >= 3:
            store.suspend_agent(agent.agent_id)
            store.add_event(
                "circuit_breaker",
                "Şüpheli MCC denemeleri — ajan askıya alındı",
                {"agent_id": agent.agent_id, "mcc": mcc},
            )
        raise PolicyViolation(f"MCC {mcc} bu ajan için izinli değil")
    if agent.spent_amount + amount > agent.max_amount:
        raise PolicyViolation("Limit aşıldı")
