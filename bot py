import os
import logging
from datetime import time
import pytz
from dotenv import load_dotenv
from telegram import Update, MenuButtonWebApp, WebAppInfo
from telegram.ext import Application, CommandHandler, ContextTypes
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from news_fetcher import get_news, format_news_message
from storage import add_subscriber, remove_subscriber, get_subscribers

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_ID = os.getenv("CHANNEL_ID")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
MINI_APP_URL = os.getenv("MINI_APP_URL", "")

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ----------------- دستورات -----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "سلام 👋\n\n"
        "من ربات اخبار مهم اقتصادی، مالی و کریپتو هستم.\n\n"
        "🔹 دستورات:\n"
        "/news — آخرین اخبار\n"
        "/subscribe — عضویت در اخبار شخصی\n"
        "/unsubscribe — لغو عضویت\n"
        "/help — راهنما\n\n"
        "از دکمه منو پایین هم می‌تونی مینی‌اپ رو باز کنی 👇"
    )
    await update.message.reply_text(text)

async def news_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ در حال دریافت آخرین اخبار...")
    news_list = get_news(limit=8, only_new=False)
    message = format_news_message(news_list)
    await update.message.reply_text(
        message, parse_mode="HTML", disable_web_page_preview=True
    )

async def subscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if add_subscriber(chat_id):
        await update.message.reply_text(
            "✅ شما با موفقیت عضو شدید.\n"
            "از این به بعد اخبار روزانه براتون ارسال می‌شه."
        )
    else:
        await update.message.reply_text("شما قبلاً عضو بودید.")

async def unsubscribe(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    if remove_subscriber(chat_id):
        await update.message.reply_text("❌ عضویت شما لغو شد.")
    else:
        await update.message.reply_text("شما عضو نبودید.")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 راهنمای ربات\n\n"
        "/start — شروع\n"
        "/news — دریافت آخرین اخبار\n"
        "/subscribe — دریافت اخبار شخصی روزانه\n"
        "/unsubscribe — لغو دریافت اخبار شخصی\n"
        "/help — نمایش این پیام\n\n"
        "ربات هر روز صبح ساعت ۹ و عصر ساعت ۱۸ اخبار مهم رو در کانال و برای اعضای سابسکرایب منتشر می‌کنه."
    )
    await update.message.reply_text(text)

async def post_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """دستور مخصوص ادمین برای ارسال فوری"""
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("شما دسترسی ندارید.")
        return
    await update.message.reply_text("در حال ارسال اخبار...")
    await send_daily_news(context)
    await update.message.reply_text("✅ ارسال انجام شد.")

# ----------------- ارسال روزانه -----------------

async def send_daily_news(context: ContextTypes.DEFAULT_TYPE):
    try:
        news_list = get_news(limit=10, only_new=True)
        if not news_list:
            logger.info("خبر جدیدی برای ارسال وجود نداشت")
            return

        message = format_news_message(news_list, is_daily=True)

        # ارسال به کانال
        if CHANNEL_ID:
            await context.bot.send_message(
                chat_id=CHANNEL_ID,
                text=message,
                parse_mode="HTML",
                disable_web_page_preview=True
            )

        # ارسال به سابسکرایبرها
        subscribers = get_subscribers()
        for chat_id in subscribers:
            try:
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode="HTML",
                    disable_web_page_preview=True
                )
            except Exception as e:
                logger.warning(f"نتوانست به {chat_id} پیام بدهد: {e}")

        logger.info(f"اخبار روزانه ارسال شد. تعداد: {len(news_list)}")

    except Exception as e:
        logger.error(f"خطا در ارسال اخبار روزانه: {e}")

# ----------------- تنظیمات اولیه -----------------

async def set_menu_button(application: Application):
    if MINI_APP_URL:
        await application.bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(
                text="📰 اخبار",
                web_app=WebAppInfo(url=MINI_APP_URL)
            )
        )

def main():
    application = Application.builder().token(BOT_TOKEN).build()

    # دستورات
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("news", news_command))
    application.add_handler(CommandHandler("subscribe", subscribe))
    application.add_handler(CommandHandler("unsubscribe", unsubscribe))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("post", post_now))

    # زمان‌بندی (تهران)
    scheduler = AsyncIOScheduler(timezone=pytz.timezone("Asia/Tehran"))
    
    # صبح ساعت ۹
    scheduler.add_job(
        send_daily_news,
        trigger="cron",
        hour=9,
        minute=0,
        args=[application]
    )
    
    # عصر ساعت ۱۸
    scheduler.add_job(
        send_daily_news,
        trigger="cron",
        hour=18,
        minute=0,
        args=[application]
    )
    
    scheduler.start()

    application.post_init = set_menu_button

    print("✅ ربات با موفقیت اجرا شد...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
