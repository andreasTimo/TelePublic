# Quickstart

This document describes a typical user flow for purchasing and using VIP access.

## User Flow

1.  **User initiates VIP purchase**
    *   The user sends the `/vip` command to the Telegram bot.
    *   The bot responds with an inline keyboard showing the available VIP packages (e.g., "One-time", "1 Day", "1 Week").

2.  **User selects a package**
    *   The user clicks on one of the package buttons (e.g., "1 Day").

3.  **Bot creates a PayPal order**
    *   The bot sends a request to the Payment API (`POST /orders`) with the user's `telegram_id` and the selected `package`.
    *   The Payment API creates a new PayPal order and returns the `approve_url`.

4.  **Bot sends payment link to user**
    *   The bot receives the `approve_url` from the Payment API.
    *   It then sends a message to the user containing the `approve_url` and a QR code generated from that URL.

5.  **User completes payment**
    *   The user clicks the `approve_url` or scans the QR code to go to the PayPal website and complete the payment.

6.  **Payment Service handles webhook**
    *   PayPal sends a webhook to the Payment Service's endpoint (`/webhooks/paypal`).
    *   The Payment Service verifies the webhook, captures the payment, and updates the user's `session` in the database to grant VIP access.

7.  **User verifies VIP status**
    *   The user sends the `/status` command to the bot.
    *   The bot reads the user's updated `session` from the database and responds with their new VIP status (e.g., "VIP access expires in: 23 hours 59 minutes").

8.  **User uses VIP feature**
    *   The user sends the `/search` command with a drama title.
    *   The bot verifies the user's VIP status, searches for the drama on Dailymotion, and returns the result.
