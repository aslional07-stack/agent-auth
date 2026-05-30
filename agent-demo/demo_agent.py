#!/usr/bin/env python3
"""Otonom seyahat ajanı — Agent-Auth MVP demo."""

from __future__ import annotations

import argparse
import secrets
import sys
import time

import httpx

from crypto_client import sign_request


API_BASE = "http://127.0.0.1:8000/api/v1"


def run_demo(api_base: str, amount: float) -> None:
    client = httpx.Client(base_url=api_base, timeout=30.0)

    print("=== Agent-Auth Demo Ajanı ===\n")

    reg = client.post(
        "/agents/register",
        json={
            "name": "Seyahat Optimizasyon Botu",
            "description": "Uçuş ve otel fiyat taraması",
            "allowed_mcc": ["4511", "7011"],
            "max_amount": 8000,
            "valid_hours": 48,
        },
    )
    reg.raise_for_status()
    data = reg.json()
    agent_id = data["agent_id"]
    private_key = data.get("private_key")
    print(f"1) Ajan kaydı: {agent_id}")

    if not private_key:
        print("\nHata: private_key alınamadı. Backend çalışıyor mu?")
        sys.exit(1)

    merchants = [
        ("4511", "Turkish Airlines", 3200.0, "İstanbul–Antalya uçuş"),
        ("7011", "Grand Plaza Hotel", amount, "2 gece konaklama"),
    ]

    for mcc, merchant, price, purpose in merchants:
        print(f"\n2) Fiyat bulundu: {merchant} — {price:.0f} TRY")
        time.sleep(0.8)

        nonce = secrets.token_hex(8)
        ts = int(time.time())
        payload = {
            "agent_id": agent_id,
            "amount": price,
            "mcc": mcc,
            "merchant_name": merchant,
            "purpose": purpose,
            "timestamp": ts,
            "nonce": nonce,
        }
        signature = sign_request(private_key, payload)

        token_res = client.post(
            "/tokens/request",
            json={**payload, "signature": signature},
        )
        token_res.raise_for_status()
        token_data = token_res.json()
        print(f"   Token alındı ({token_data['verification_ms']:.2f} ms): {token_data['ephemeral_token']}")

        checkout_res = client.post(
            "/checkout",
            json={
                "ephemeral_token": token_data["ephemeral_token"],
                "merchant_name": merchant,
                "amount": price,
            },
        )
        checkout_res.raise_for_status()
        tx = checkout_res.json()
        print(f"   Ödeme onaylandı ({tx['processed_ms']:.2f} ms): {tx['transaction_id']}")

    agent = client.get(f"/agents/{agent_id}").json()
    print(f"\n3) Toplam harcama: {agent['spent_amount']:.0f} / {agent['max_amount']:.0f} TRY")
    print("\nDashboard: http://localhost:5173")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default=API_BASE)
    parser.add_argument("--hotel-amount", type=float, default=3250.0)
    args = parser.parse_args()
    run_demo(args.api, args.hotel_amount)
