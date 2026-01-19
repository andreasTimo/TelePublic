# Tasks: Telegram VIP Bot

**Input**: Design documents from `/specs/001-build-a-telegram/`

## Phase 3.1: Setup
- [X] T001 Create the project directory structure as defined in `plan.md`.
- [X] T002 Create `docker-compose.yml` with service definitions for `db`, `bot`, and `payment_api`.
- [X] T003 Create `.env.example` with all required environment variables.
- [X] T004 Initialize Alembic in the `migrations/` directory and create the initial migration for the `session` and `payment` tables.
- [X] T005 Configure `cloudflared/config.yml` for the `bots.n8ntesting.my.id` and `paypal.n8ntesting.my.id` hostnames.

## Phase 3.2: Core Implementation (Bot)
- [X] T006 [P] Implement the SQLAlchemy ORM models for `session` and `payment` in `bot/models.py`.
- [X] T007 [P] Implement Pydantic settings management in `bot/settings.py`.
- [X] T008 [P] Implement database engine and session management in `bot/db.py`.
- [X] T009 [P] Implement the Dailymotion API client in `bot/dm_client.py`, including authentication and retry logic.
- [X] T010 Implement the Telegram bot command handlers in `bot/telegram_bot.py` for `/id`, `/status`, `/vip`, `/search`, and `/list`.
- [X] T011 Implement the FastAPI application in `bot/app.py` to handle the Telegram webhook.
- [X] T012 Implement utility functions in `bot/utils.py` for title normalization, text chunking, and QR code generation.

## Phase 3.3: Core Implementation (Payment API)
- [X] T013 [P] Implement the SQLAlchemy ORM models in `payment_api/src/payment_api/models.py` (can be copied from the bot service).
- [X] T014 [P] Implement Pydantic settings management in `payment_api/src/payment_api/settings.py`.
- [X] T015 [P] Implement database engine and session management in `payment_api/src/payment_api/db.py`.
- [X] T016 Implement the `/orders` endpoint in `payment_api/src/payment_api/routers/orders.py`.
- [X] T017 Implement the `/webhooks/paypal` endpoint in `payment_api/src/payment_api/routers/paypal.py`.
- [X] T018 Implement the main FastAPI application in `payment_api/src/payment_api/main.py`.

## Phase 3.4: Testing
- [X] T019 [P] Write unit tests for the Telegram bot handlers in `bot/tests/test_handlers.py`.
- [X] T020 [P] Write unit tests for the Dailymotion client in `bot/tests/test_dm_client.py`.
- [X] T021 [P] Write unit tests for the VIP status logic in `bot/tests/test_status_logic.py`.
- [X] T022 [P] Write unit tests for the `/orders` endpoint in `payment_api/tests/test_orders.py`.
- [X] T023 [P] Write unit tests for the `/webhooks/paypal` endpoint in `payment_api/tests/test_webhooks.py`.
- [X] T024 Write an integration test for the end-to-end user flow, from creating an order to verifying VIP status.

## Phase 3.5: Polish & Deployment
- [X] T025 [P] Create a `Dockerfile` for the `bot` service.
- [X] T026 [P] Create a `Dockerfile` for the `payment_api` service.
- [X] T027 Write a `README.md` with detailed setup, configuration, and deployment instructions.
- [X] T028 Finalize `docker-compose.yml` with health checks, restart policies, and volume mounts for production.
- [X] T029 Run the Alembic migration to create the database tables.
- [X] T030 Manually test the full user flow in a staging environment.
