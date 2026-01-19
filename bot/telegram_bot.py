from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, filters, CallbackContext, CallbackQueryHandler
import httpx
import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from settings import settings
from db import get_db, SessionLocal
from models import Session, DramaTitle
from dm_client import dm_client
from utils import normalize_title, chunk_text, humanize_timedelta

import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def refresh_drama_cache():
    logger.info("Starting daily drama cache refresh...")
    try:
        videos = await dm_client.list_videos()
        if not videos:
            logger.warning("No videos fetched from DailyMotion.")
            return

        db = SessionLocal()
        try:
            # Clear existing data
            db.query(DramaTitle).delete()
            
            # Insert new data
            for v in videos:
                dt = DramaTitle(
                    id=v['id'],
                    title=v['title'],
                    url=v['url'],
                    thumbnail_360_url=v.get('thumbnail_360_url')
                )
                db.add(dt)
            db.commit()
            logger.info(f"Successfully refreshed drama cache with {len(videos)} titles.")
        except Exception as e:
            logger.error(f"Database error during cache refresh: {e}")
            db.rollback()
        finally:
            db.close()
    except Exception as e:
        logger.error(f"Error refreshing drama cache: {repr(e)}")

async def id_command(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text(f"Your Telegram ID is: {update.message.from_user.id}")

async def start_help_command(update: Update, context: CallbackContext) -> None:
    help_text = """
Welcome to the bot! Here are the available commands:

/start, /help - Show this help message
/id - Get your unique Telegram ID
/status - Check your current VIP status
/vip - Show options to purchase VIP access
/list - List all available videos
/s <title> - Search for a specific video by its title
"""
    await update.message.reply_text(help_text)


async def status_command(update: Update, context: CallbackContext) -> None:
    db = next(get_db())
    session = db.query(Session).filter(Session.telegram_id == update.message.from_user.id).first()

    has_active_subscription = False
    if session and session.expires_at:
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        if session.expires_at > now_utc:
            has_active_subscription = True

    has_passes = session and session.vip_one_time > 0

    if not has_active_subscription and not has_passes:
        await vip_command(update, context)
        return

    status_text = ""
    if has_active_subscription:
        remaining_time = session.expires_at - datetime.datetime.now(datetime.timezone.utc)
        status_text += f"Your VIP access expires in: {humanize_timedelta(remaining_time)}\n"
    
    if has_passes:
        status_text += f"You have {session.vip_one_time} VIP pass.\n"

    await update.message.reply_text(status_text)

async def vip_command(update: Update, context: CallbackContext) -> None:
    keyboard = [
        [InlineKeyboardButton("Consumable VIP Pass ($1) (stackable)", callback_data="one-time")],
        [InlineKeyboardButton("1 Day ($3)", callback_data="1-day")],
        [InlineKeyboardButton("1 Week ($5)", callback_data="1-week")],
        [InlineKeyboardButton("2 Weeks ($8.99)", callback_data="2-weeks")],
        [InlineKeyboardButton("1 Month ($15)", callback_data="1-month")],
        [InlineKeyboardButton("6 Months ($79.99)", callback_data="6-months")],
        [InlineKeyboardButton("1 Year ($129.99)", callback_data="1-year")],
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("Please choose a VIP package:", reply_markup=reply_markup)

async def search_command(update: Update, context: CallbackContext) -> None:
    db = next(get_db())
    session = db.query(Session).filter(Session.telegram_id == update.message.from_user.id).first()
    if not session or (not session.expires_at and not session.vip_one_time):
        await vip_command(update, context)
        return

    if not context.args:
        await update.message.reply_text("Usage: /s <title>")
        return

    query = normalize_title(" ".join(context.args))
    
    # Fetch videos from DB
    db = next(get_db())
    drama_titles = db.query(DramaTitle).all()
    
    # Convert to list of dicts to match previous logic or just use objects
    # Filtering in Python to support the normalize_title logic which removes special chars
    results = []
    for dt in drama_titles:
        if query in normalize_title(dt.title):
            results.append({
                'id': dt.id,
                'title': dt.title,
                'url': dt.url,
                'thumbnail_360_url': dt.thumbnail_360_url
            })

    if not results:
        await update.message.reply_text("Not found")
    elif len(results) == 1:
        video = results[0]
        await context.bot.send_photo(
            chat_id=update.effective_chat.id,
            photo=video['thumbnail_360_url'],
            caption=f"{video['title']}\n{video['url']}"
        )
        # Consume VIP pass
        if session.expires_at is None and session.vip_one_time > 0:
            session.vip_one_time -= 1
            db.commit()
    elif len(results) <= 10:
        keyboard = [
            [InlineKeyboardButton(res['title'], callback_data=f"search_result:{res['id']}")] for res in results
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await update.message.reply_text("Please choose a video:", reply_markup=reply_markup)
    else:
        await update.message.reply_text("Please be more specific with the title.")

async def list_command(update: Update, context: CallbackContext) -> None:
    db = next(get_db())
    drama_titles = db.query(DramaTitle).all()

    if not drama_titles:
        await update.message.reply_text("No videos found.")
        return

    video_titles = [dt.title for dt in drama_titles]
    text = "\n".join(video_titles)

    for chunk in chunk_text(text):
        await update.message.reply_text(chunk)

async def button_callback(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    await query.answer()

    package = query.data
    telegram_id = query.from_user.id

    # Call payment API to create order
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{settings.payment_api_base_url}/orders",
                json={"telegram_id": telegram_id, "package": package},
            )
            response.raise_for_status()
            approve_url = response.json()["approve_url"]
    except httpx.HTTPStatusError:
        await query.edit_message_text(text="There was an error processing your payment request. Please try again in a few minutes.")
        return

    # Edit the original message to remove the keyboard and show a new message
    await query.edit_message_text(text="Please scan this QR code for payment")

    # Send QR code with a payment button
    keyboard = [[InlineKeyboardButton("Pay with PayPal", url=approve_url)]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    qr_code_url = f"https://api.qrserver.com/v1/create-qr-code/?size=300x300&data={approve_url}"
    await context.bot.send_photo(
        chat_id=telegram_id, 
        photo=qr_code_url, 
        caption="Scan the QR code or use the button below to pay.",
        reply_markup=reply_markup
    )

async def search_result_callback(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    await query.answer()

    video_id = query.data.split(':')[1]
    
    db = next(get_db())
    video = db.query(DramaTitle).filter(DramaTitle.id == video_id).first()

    if not video:
        await query.edit_message_text(text="Sorry, this video could not be found.")
        return

    await query.edit_message_text(text=f"You selected: {video.title}")
    await context.bot.send_photo(
        chat_id=update.effective_chat.id,
        photo=video.thumbnail_360_url,
        caption=f"{video.title}\n{video.url}"
    )

    # Consume VIP pass
    session = db.query(Session).filter(Session.telegram_id == query.from_user.id).first()
    if session and session.expires_at is None and session.vip_one_time > 0:
        session.vip_one_time -= 1
        db.commit()

async def extend_hidden_command(update: Update, context: CallbackContext) -> None:
    """Hidden command to manually extend VIP status. Format: /extend101+period <days>"""
    text = update.message.text
    try:
        parts = text.split()
        if len(parts) != 2:
            return # Silent fail for hidden command

        days = int(parts[1])
        telegram_id = update.message.from_user.id
        
        db = SessionLocal()
        try:
            user = db.query(Session).filter(Session.telegram_id == telegram_id).first()
            now = datetime.datetime.now(datetime.timezone.utc)
            
            if user:
                if user.expires_at and user.expires_at > now:
                    user.expires_at += datetime.timedelta(days=days)
                else:
                    user.expires_at = now + datetime.timedelta(days=days)
            else:
                user = Session(
                    telegram_id=telegram_id,
                    expires_at=now + datetime.timedelta(days=days),
                    vip_one_time=0
                )
                db.add(user)
            
            db.commit()
            await update.message.reply_text(f"VIP status extended by {days} days.")
            logger.info(f"User {telegram_id} used hidden command to extend VIP by {days} days.")
            
        except Exception as e:
            logger.error(f"Error in hidden extend command: {e}")
            db.rollback()
            await update.message.reply_text("Error processing extension.")
        finally:
            db.close()
            
    except ValueError:
        pass # Silent fail if days is not an int

scheduler = AsyncIOScheduler()

async def post_init(application: Application) -> None:
    try:
        scheduler.add_job(dm_client.get_access_token, "interval", hours=10)
        # Schedule refresh at 09:00 GMT+7 (Asia/Bangkok)
        scheduler.add_job(
            refresh_drama_cache, 
            "cron", 
            hour=9, 
            minute=0, 
            timezone=datetime.timezone(datetime.timedelta(hours=7))
        )
        scheduler.start()
        logger.info("Scheduler started.")
        
        await dm_client.get_access_token()
        logger.info("Initial DailyMotion access token fetched.")
        
        # Run refresh on startup so DB is not empty
        await refresh_drama_cache()
    except Exception as e:
        logger.error(f"Error during post_init: {e}")

async def post_shutdown(application: Application) -> None:
    scheduler.shutdown()
    await dm_client.close()

application = (
    Application.builder()
    .token(settings.telegram_bot_token)
    .post_init(post_init)
    .post_shutdown(post_shutdown)
    .build()
)

application.add_handler(CommandHandler("start", start_help_command))
application.add_handler(CommandHandler("help", start_help_command))
application.add_handler(CommandHandler("id", id_command))
application.add_handler(CommandHandler("status", status_command))
application.add_handler(CommandHandler("vip", vip_command))
application.add_handler(CommandHandler("s", search_command))
application.add_handler(CommandHandler("list", list_command))

# Hidden command handler
application.add_handler(MessageHandler(filters.Regex(r'^/extend101\+period\s+\d+$'), extend_hidden_command))

# Handler for VIP payments
application.add_handler(CallbackQueryHandler(button_callback, pattern=r"^(?!search_result:).+$"))
# Handler for search results
application.add_handler(CallbackQueryHandler(search_result_callback, pattern=r"^search_result:"))

if __name__ == '__main__':
    application.run_polling()
