# Telegram VIP Bot

A feature-rich Telegram bot designed to manage VIP access, process payments via PayPal, and provide efficient video searching capabilities via DailyMotion integration.

## 🚀 Features

*   **VIP Membership Management**:
    *   One-time consumable passes.
    *   Time-based subscriptions (Day, Week, Month, Year).
    *   Real-time status checks.
*   **Video Integration**:
    *   **High-Performance Search**: Locally caches DailyMotion video titles for instant `/s` and `/list` results.
    *   **Daily Updates**: Automatically refreshes the video database daily at 09:00 (GMT+7).
    *   **Smart Search**: Normalized text search to find drama titles easily.
*   **Payments**:
    *   Integrated PayPal checkout.
    *   Automated webhook processing for instant VIP activation.
    *   QR code generation for easy mobile payments.

## 🛠 Tech Stack

*   **Language**: Python 3.11
*   **Framework**: FastAPI (Webhooks) & `python-telegram-bot` (Async)
*   **Database**: PostgreSQL 15
*   **ORM**: SQLAlchemy + Alembic (Migrations)
*   **Job Queue**: APScheduler (AsyncIO)
*   **Infrastructure**: Docker & Docker Compose
*   **Tunneling**: Cloudflare Tunnel (`cloudflared`)

## 🤖 Commands

| Command | Description |
| :--- | :--- |
| `/start` | Initialize the bot and show the welcome message. |
| `/help` | Show the list of available commands. |
| `/s <title>` | Search for a specific drama/video title. |
| `/list` | List all available videos (paginated). |
| `/vip` | View and purchase VIP packages. |
| `/status` | Check your current VIP subscription or pass balance. |
| `/id` | Get your unique Telegram User ID. |

## ⚙️ Configuration

Create a `.env` file in the root directory based on `.env.example`. Ensure the following variables are set:

### Telegram & General
*   `TELEGRAM_BOT_TOKEN`: Your BotFather token.
*   `TELEGRAM_WEBHOOK_URL`: Public URL where the bot receives updates (e.g., via Cloudflare).
*   `TELEGRAM_WEBHOOK_SECRET`: A random string for security.

### Database
*   `DATABASE_URL`: `postgresql://user:password@db:5432/vipdb`

### PayPal Integration
*   `PAYMENT_API_BASE_URL`: URL of the internal payment service (usually `http://payment_api:8000`).
*   `PAYPAL_ENV`: `sandbox` or `live`.
*   `PAYPAL_CLIENT_ID`: Your PayPal REST API Client ID.
*   `PAYPAL_CLIENT_SECRET`: Your PayPal REST API Secret.
*   `PAYPAL_WEBHOOK_ID`: Webhook ID for `PAYMENT.CAPTURE.COMPLETED` events.

### DailyMotion Integration
*   `DM_CLIENT_ID`: API Key.
*   `DM_CLIENT_SECRET`: API Secret.
*   `DM_USERNAME`: Target account username to fetch videos from.
*   `DM_PASSWORD`: Account password.
*   `DM_SCOPE`: Required scopes (e.g., `manage_videos` or `read`).

## 🐳 Running with Docker

1.  **Build and Start:**
    ```bash
    docker compose up -d --build
    ```

2.  **Run Database Migrations:**
    ```bash
    docker compose exec bot alembic upgrade head
    ```

3.  **Initial Data Fetch:**
    The bot will automatically fetch video data on the first startup. You can check the progress with:
    ```bash
    docker compose logs -f bot
    ```

## 🛠 Management Commands

### Manually Extend VIP Access (via Terminal)
To manually grant or extend a user's VIP subscription via SSH/Terminal:

```bash
docker compose exec bot python3 extend_vip.py <Telegram_ID> <Days>
```

**Example:**
```bash
docker compose exec bot python3 extend_vip.py 123456789 30
```

### Manually Extend VIP Access (via Telegram)
You can also extend your own VIP status directly within Telegram using a hidden command:

**Command Format:** `/extend101+period <days>`

*   **Example:** Send `/extend101+period 30` to the bot to add 30 days to your account.
*   **Note:** This command is hidden from the `/help` menu.

## 📝 Development

*   **Local Testing**: Use `cloudflared` or `ngrok` to expose your local port 8080 (bot) and 8000 (payment) to Telegram/PayPal.
*   **Manual Cache Refresh**: The cache auto-refreshes daily. To force it, restart the bot container:
    ```bash
    docker compose restart bot
    ```