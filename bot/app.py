from fastapi import FastAPI, Request, Response
import telegram
from telegram_bot import application, post_init
from settings import settings
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = FastAPI()

@app.on_event("startup")
async def startup():
    logger.info("FastAPI startup event triggered.")
    try:
        await application.initialize()
        await post_init(application)
        logger.info("Telegram application initialized.")
        await application.bot.set_webhook(
            url=settings.telegram_webhook_url,
            secret_token=settings.telegram_webhook_secret,
            allowed_updates=["message", "callback_query"]
        )
        logger.info("Webhook set.")
    except Exception as e:
        logger.error(f"Error during startup: {e}")

@app.post("/telegram/webhook")
async def webhook(request: Request):
    update = telegram.Update.de_json(await request.json(), application.bot)
    await application.process_update(update)
    return Response(status_code=200)

@app.get("/healthz")
async def health():
    return {"status": "ok"}
