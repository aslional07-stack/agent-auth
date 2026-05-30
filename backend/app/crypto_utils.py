import base64
import hashlib
import json
import time
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)


def generate_keypair() -> tuple[str, str]:
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    priv_b64 = base64.urlsafe_b64encode(
        private_key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        )
    ).decode()
    pub_b64 = base64.urlsafe_b64encode(
        public_key.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw,
        )
    ).decode()
    return priv_b64, pub_b64


def canonical_payload(payload: dict[str, Any]) -> bytes:
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()


def sign_payload(private_key_b64: str, payload: dict[str, Any]) -> str:
    private_key = Ed25519PrivateKey.from_private_bytes(
        base64.urlsafe_b64decode(private_key_b64.encode())
    )
    signature = private_key.sign(canonical_payload(payload))
    return base64.urlsafe_b64encode(signature).decode()


def verify_signature(public_key_b64: str, payload: dict[str, Any], signature_b64: str) -> bool:
    try:
        public_key = Ed25519PublicKey.from_public_bytes(
            base64.urlsafe_b64decode(public_key_b64.encode())
        )
        signature = base64.urlsafe_b64decode(signature_b64.encode())
        public_key.verify(signature, canonical_payload(payload))
        return True
    except Exception:
        return False


def proof_hash(agent_id: str, amount: float, mcc: str, nonce: str) -> str:
    raw = f"{agent_id}:{amount}:{mcc}:{nonce}:{int(time.time() * 1000)}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]
