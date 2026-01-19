<!--
Sync Impact Report:
- Version change: 0.0.0 → 1.0.0
- List of modified principles: N/A (Initial creation)
- Added sections: All principles
- Removed sections: N/A
- Templates requiring updates:
  - ✅ .specify/templates/plan-template.md
  - ✅ .specify/templates/spec-template.md
  - ✅ .specify/templates/tasks-template.md
- Follow-up TODOs:
  - TODO(RATIFICATION_DATE): Set initial adoption date.
-->
# Telegram VIP bot Constitution

## Core Principles

### I. Architecture & Boundaries
The bot ONLY creates PayPal orders and returns approve URL + QR; it NEVER captures or marks payments; VIP state is read from DB updated by an external Payment Service via webhooks.
Enforce idempotency on payments (unique paypal_order_id) and safe retries; unpaid rows auto-purged after 24h.

### II. Security & Compliance
Secrets only via env (.env/.secrets), never logged; minimize PII (store Telegram ID, necessary timestamps/flags only).
Validate and sanitize all user inputs; structured logging with PII scrubbing.

### III. Code Quality & Testing
Python 3.12, strict typing (mypy), ruff/black, pytest (incl. pytest-asyncio); >80% coverage on core flows (/vip, /search, /list).
Contract tests for DB repo + Dailymotion client; smoke test for Telegram webhook/polling handler.

### IV. Reliability & Performance
Async I/O with timeouts and exponential backoff; connection pooling for HTTP.
Dailymotion: cache access_token; on API errors: up to 3 retries with 10s delay and user feedback.

### V. UX Consistency (Telegram)
Respect 4096-char limit; paginate /list; clear error messages; always show the /vip keyboard when access is denied.
QR code via https://api.qrserver.com/v1/create-qr-code/?size=300x300&data=<approve_url>.

### VI. Data & VIP Rules
Timed VIP is additive; one-time VIP is consumed only after a successful /search result; always consume session before one-time.

### VII. Delivery & Ops
Containerized build, pinned deps, health checks; env validation on startup; DB migrations versioned.
Observability: JSON logs with request IDs; minimal metrics for command usage and external-API failures.

## Governance
Changes to these principles require PR review; record rationale in constitution.md with a date.

**Version**: 1.0.0 | **Ratified**: TODO(RATIFICATION_DATE): Set initial adoption date. | **Last Amended**: 2025-09-25
