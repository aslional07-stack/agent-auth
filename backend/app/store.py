from __future__ import annotations

import secrets
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from threading import Lock
from typing import Any, Dict, List, Optional

from app.models import AgentStatus


@dataclass
class AgentRecord:
    agent_id: str
    name: str
    description: Optional[str]
    public_key: str
    private_key: str
    allowed_mcc: List[str]
    max_amount: float
    spent_amount: float = 0.0
    valid_until: datetime = field(default_factory=lambda: datetime.utcnow() + timedelta(hours=48))
    status: AgentStatus = AgentStatus.ACTIVE
    failed_attempts: int = 0


@dataclass
class EphemeralToken:
    token_id: str
    agent_id: str
    amount: float
    mcc: str
    merchant_name: str
    purpose: str
    expires_at: datetime
    used: bool = False


class InMemoryStore:
    def __init__(self) -> None:
        self._lock = Lock()
        self.agents: dict[str, AgentRecord] = {}
        self.tokens: dict[str, EphemeralToken] = {}
        self.transactions: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    def add_event(self, event_type: str, message: str, data: Optional[Dict[str, Any]] = None) -> None:
        with self._lock:
            self.events.append(
                {
                    "id": str(uuid.uuid4()),
                    "type": event_type,
                    "message": message,
                    "data": data or {},
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                }
            )
            if len(self.events) > 200:
                self.events = self.events[-200:]

    def list_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        with self._lock:
            return list(reversed(self.events[-limit:]))

    def create_agent(self, **kwargs: Any) -> AgentRecord:
        agent_id = f"agt_{secrets.token_hex(6)}"
        priv, pub = kwargs.pop("keypair")
        record = AgentRecord(
            agent_id=agent_id,
            public_key=pub,
            private_key=priv,
            **kwargs,
        )
        with self._lock:
            self.agents[agent_id] = record
        return record

    def get_agent(self, agent_id: str) -> Optional[AgentRecord]:
        return self.agents.get(agent_id)

    def suspend_agent(self, agent_id: str) -> None:
        agent = self.agents.get(agent_id)
        if agent:
            agent.status = AgentStatus.SUSPENDED

    def create_token(self, **kwargs: Any) -> EphemeralToken:
        token_id = f"eph_{secrets.token_hex(8)}"
        token = EphemeralToken(token_id=token_id, **kwargs)
        with self._lock:
            self.tokens[token_id] = token
        return token

    def get_token(self, token_id: str) -> Optional[EphemeralToken]:
        return self.tokens.get(token_id)

    def mark_token_used(self, token_id: str) -> None:
        token = self.tokens.get(token_id)
        if token:
            token.used = True

    def add_transaction(self, tx: Dict[str, Any]) -> None:
        with self._lock:
            self.transactions.append(tx)

    def list_transactions(self, limit: int = 20) -> List[Dict[str, Any]]:
        with self._lock:
            return list(reversed(self.transactions[-limit:]))


store = InMemoryStore()
