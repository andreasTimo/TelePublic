# Deployment Guide

This guide details how to deploy the Telegram VIP Bot, including fresh installations and restoring from backups.

## ✅ Prerequisites

*   [Docker Engine](https://docs.docker.com/engine/install/)
*   [Docker Compose](https://docs.docker.com/compose/install/)
*   Git
*   A valid `.env` file (see `README.md` for details).

## 🚀 Scenario A: Fresh Deployment

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/your-repo/Telebot.git
    cd Telebot
    ```

2.  **Configure Environment:**
    Create your `.env` file:
    ```bash
    cp .env.example .env
    # Edit .env with your actual credentials
    nano .env
    ```

3.  **Start Services:**
    Build and start the container fleet:
    ```bash
    docker compose up -d --build
    ```

4.  **Apply Database Migrations:**
    Initialize the database schema:
    ```bash
    docker compose exec bot alembic upgrade head
    ```

5.  **Verify Deployment:**
    Check logs to ensure the bot has started and the initial cache refresh is complete:
    ```bash
    docker compose logs -f bot
    ```
    *Look for: "Successfully refreshed drama cache with X titles."*

## 🔄 Scenario B: Restore from Backup

If you have a `dump.sql` file and want to migrate your data to a new server:

1.  **Setup Files:**
    Copy `docker-compose.yml`, `.env`, and your `dump.sql` to the server.

2.  **Start Database Only:**
    ```bash
    docker compose up -d db
    ```
    *Wait 10-15 seconds for Postgres to initialize.*

3.  **Restore Data:**
    ```bash
    cat dump.sql | docker compose exec -T db psql -U user -d vipdb
    ```

4.  **Start Remaining Services:**
    ```bash
    docker compose up -d
    ```

## 🛠 Troubleshooting

### Bot not responding to commands
*   Check if the webhook is set correctly:
    ```bash
    docker compose logs bot | grep "Webhook set"
    ```
*   Verify the Cloudflare tunnel is running:
    ```bash
    docker compose logs cloudflared
    ```

### Search returns "Not found" or List is empty
*   The initial cache population might have failed or is still running.
*   Check the logs for errors:
    ```bash
    docker compose logs bot | grep "refresh_drama_cache"
    ```
*   Force a refresh by restarting the bot:
    ```bash
    docker compose restart bot
    ```

### Database Connection Errors
*   Ensure the `db` service is healthy:
    ```bash
    docker compose ps
    ```
*   Check credentials in `.env` match `docker-compose.yml`.