from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class AgentStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"


class RegisterAgentRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=80)
    description: Optional[str] = None
    allowed_mcc: List[str] = Field(default_factory=lambda: ["4511", "7011"])
    max_amount: float = Field(..., gt=0, le=1_000_000)
    valid_hours: int = Field(default=48, ge=1, le=168)


class RegisterAgentResponse(BaseModel):
    agent_id: str
    public_key: str
    policy_id: str
    message: str
    private_key: Optional[str] = None


class RequestTokenRequest(BaseModel):
    agent_id: str
    amount: float = Field(..., gt=0)
    mcc: str = Field(..., pattern=r"^\d{4}$")
    merchant_name: str
    purpose: str
    timestamp: int
    nonce: str
    signature: str


class RequestTokenResponse(BaseModel):
    ephemeral_token: str
    expires_at: datetime
    approved_amount: float
    verification_ms: float


class CheckoutRequest(BaseModel):
    ephemeral_token: str
    merchant_name: str
    amount: float = Field(..., gt=0)


class CheckoutResponse(BaseModel):
    transaction_id: str
    status: str
    amount: float
    merchant_name: str
    processed_ms: float


class AgentInfo(BaseModel):
    agent_id: str
    name: str
    status: AgentStatus
    allowed_mcc: List[str]
    max_amount: float
    spent_amount: float
    valid_until: datetime


class EventPayload(BaseModel):
    type: str
    message: str
    data: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)
