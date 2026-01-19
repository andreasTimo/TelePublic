# Data Model

## Database Schema

The database will have two tables: `session` and `payment`.

### `session` table

```sql
CREATE TABLE session (
    telegram_id BIGINT PRIMARY KEY,
    expires_at TIMESTAMPTZ,
    vip_one_time BOOLEAN NOT NULL DEFAULT FALSE
);
```

### `payment` table

```sql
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
