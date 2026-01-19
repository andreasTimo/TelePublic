# Implementation Plan: Telegram VIP Bot

**Branch**: `001-build-a-telegram` | **Date**: 2025-09-25 | **Spec**: [link to spec.md]

## Summary
Build a **webhook-first Telegram VIP bot** that (a) **creates PayPal Checkout orders** for six purchase options, (b) **returns the approve URL + a QR image** to the user, and (c) **delegates all payment verification/capture + VIP entitlement updates** to a separate **Payment Service** via **PayPal webhooks**. The bot **never** self-marks users as paid; it **reads VIP status** from a shared database. VIP access supports **stackable timed sessions** and a **one-time pass** (consumed after one successful `/search`). The bot also integrates with **Dailymotion** (password grant) for `/list` and `/search`.

Ingress is provided by your **Cloudflare Tunnel** with:
* Telegram bot webhook at `https://bots.n8ntesting.my.id/telegram/webhook` → `http://bot:8080`
* Payment API at `https://paypal.n8ntesting.my.id` → `http://paypal:8000`

## Technical Context
**Language/Version**: Python 3.11
**Primary Dependencies**: FastAPI, python-telegram-bot v21 (async, webhook), httpx, SQLAlchemy, Pydantic, Alembic
**Storage**: PostgreSQL 15 (shared schema: `session`, `payment`)
**Testing**: pytest + httpx.AsyncClient + PTB app unit tests + faker + time-travel for expiry tests
**Target Platform**: Linux server in Docker; Cloudflared for public ingress
**Project Type**: Single repository, **two services** (`bot`, `payment_api`), plus `db`
**Performance Goals**:
* Bot p95 handler latency < 200 ms (excluding third-party APIs)
* Payment API p95 < 250 ms for `/orders`
* Sustain 30 req/s per service instance; horizontal scale via Docker replicas
**Constraints**:
* Telegram 4096-char limit → chunked pagination for `/list`
* Webhook security: validate `X-Telegram-Bot-Api-Secret-Token`
* Idempotent payments: `payment.paypal_order_id` UNIQUE
* Unpaid `payment` rows auto-pruned after 24 h
**Scale/Scope**:
* Up to 10k MAU, 100 simultaneous checkouts, < 5 GB total DB footprint in year 1

## Constitution Check
*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

1. **Architecture & Boundaries**: The plan adheres to the principle of separating the bot from the payment service. The bot only creates orders and the payment service handles webhooks.
2. **Security & Compliance**: The plan includes validating the Telegram webhook secret token and using environment variables for secrets.
3. **Code Quality & Testing**: The plan specifies using Python 3.11, pytest, and other modern tools.
4. **Reliability & Performance**: The plan includes performance goals and a retry policy for the Dailymotion API.
5. **UX Consistency**: The plan addresses the Telegram character limit with pagination.
6. **Data & VIP Rules**: The plan correctly implements the VIP rules for stacking and consumption.
7. **Delivery & Ops**: The plan uses Docker, Alembic for migrations, and health checks.

## Project Structure
Monorepo with enforced layout and Dockerized services.
```
repo/
├── docker-compose.yml
├── .env.example
├── README.md
├── migrations/         # Alembic (shared schema)
├── cloudflared/
│   └── config.yml      # ingress: bots/paypal + 404 catch-all
├── bot/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app.py            # FastAPI app; /telegram/webhook; sets webhook on startup
│   ├── telegram_bot.py   # PTB v21 app, handlers (/id, /status, /vip, /search, /list)
│   ├── dm_client.py      # Dailymotion auth/list/search with retries
│   ├── models.py         # SQLAlchemy ORM: Session, Payment (mapped to shared tables)
│   ├── db.py             # engine, sessionmaker, health check
│   ├── settings.py       # Pydantic settings from ENV
│   └── utils.py          # title normalization, text chunking, QR helper
│   └── tests/
│       ├── test_handlers.py
│       ├── test_dm_client.py
│       └── test_status_logic.py
└── payment_api/
    ├── Dockerfile
    ├── requirements.txt
    └── src/payment_api/
        ├── main.py         # FastAPI; health; mounts routers
        ├── routers/
        │   ├── orders.py     # POST /orders -> create PayPal order; persist payment row
        │   └── paypal.py     # POST /webhooks/paypal -> verify, capture, update entitlements
        ├── models.py       # same ORM entities (shared tables)
        ├── db.py           # engine, sessionmaker
        ├── settings.py     # PayPal env + secrets
        └── tests/
            ├── test_orders.py
            └── test_webhooks.py
```

## Phase 0: Outline & Research
No research is needed as the technical context is well-defined.

## Phase 1: Design & Contracts

### Data Model
The following SQL statements will be used for the database migration:
```sql
CREATE TABLE session (
    telegram_id BIGINT PRIMARY KEY,
    expires_at TIMESTAMPTZ,
    vip_one_time BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE payment (
    id BIGSERIAL PRIMARY KEY,
    telegram_id BIGINT NOT NULL,
    paypal_order_id TEXT UNIQUE,
    package TEXT NOT NULL,
    paid BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ON payment (telegram_id, created_at);
```

### API Contracts
The bot will communicate with the payment API.

*   **`POST /orders`**: Creates a PayPal order.
    *   Request: `{ "telegram_id": int, "package": str }`
    *   Response: `{ "approve_url": str }`

The payment API will receive webhooks from PayPal.

*   **`POST /webhooks/paypal`**: Handles PayPal webhooks.

### Quickstart
A user interacts with the bot:
1.  User sends `/vip`.
2.  Bot shows a keyboard with VIP options.
3.  User selects "1 Day".
4.  Bot calls the payment API to create an order.
5.  Bot receives an `approve_url` and sends it to the user with a QR code.
6.  User pays.
7.  Payment API receives a webhook from PayPal, verifies it, and updates the user's `session` in the database.
8.  User sends `/status` and sees their new VIP status.

## Phase 2: Task Planning Approach
The `/tasks` command will generate a detailed task list based on this plan.

## Progress Tracking
- [X] Phase 0: Research complete
- [ ] Phase 1: Design complete
- [ ] Phase 2: Task planning complete
- [ ] Phase 3: Tasks generated
- [ ] Phase 4: Implementation complete
- [ ] Phase 5: Validation passed