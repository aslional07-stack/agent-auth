# Agent-Auth — Executive Summary (1 page)

## What

**Agent-Auth** is an **M2M payment authorization protocol** that lets AI agents spend on behalf of users **without human OTP loops**, using cryptographic identity and ephemeral, context-aware limits.

## Problem

Banking rails assume human-in-the-loop approval. Legitimate autonomous agents trigger high-frequency micro-transactions that fraud engines classify as bots; cards get blocked and commerce stalls. Static virtual cards and classic open-banking flows are not built for **24/7, policy-scoped agent commerce**.

## Solution

1. User defines an **agent policy** (cap, MCC categories, TTL) via mobile/bank channel.
2. Agent requests a token with a **cryptographic signature** — no PAN/CVV exposure.
3. Platform issues a **short-lived, category-scoped payment credential**.
4. Transaction flows through a **verified-agent path**, reducing false-positive blocks.

## Product status

- **Working MVP:** REST API + live demo dashboard
- **Demo:** Travel agent — airline + hotel, 6,450 TRY total
- **Phase 2:** zk-SNARK proofs, stream analytics, ISO 20022 `<AgtInf>` extension

## Business model

Platform license with pilot bank/PSP; later per-verified-transaction B2B API fees and premium multi-agent subscriptions.

## Differentiation

Incumbents often treat agents as threats; Agent-Auth treats them as **bounded, verifiable actors** with explicit policy and crypto handshake.

## Contact

[Name] · [Email] · [LinkedIn]
