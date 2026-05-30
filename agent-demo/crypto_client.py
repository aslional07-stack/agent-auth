import base64
import json
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def sign_request(private_key_b64: str, payload: dict[str, Any]) -> str:
    private_key = Ed25519PrivateKey.from_private_bytes(
        base64.urlsafe_b64decode(private_key_b64.encode())
    )
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    signature = private_key.sign(body)
    return base64.urlsafe_b64encode(signature).decode()
