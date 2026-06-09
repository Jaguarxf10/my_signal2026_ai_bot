import os
import asyncio
import logging
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from telegram import Bot
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from telegram import Update
from analysis import get_xauusd_analysis

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# =============================================
# SOZLAMALAR - shu yerga o'z tokenlaringizni kiriting
# =============================================
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID", "@your_channel_username")
ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY", "YOUR_ALPHAVANTAGE_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "YOUR_GROQ_KEY")
SIGNAL_INTERVAL_HOURS = int(os.getenv("SIGNAL_INTERVAL_HOURS", "4"))
# =============================================

async def send_signal_to_channel(bot: Bot):
    """Tahlil qilib kanalga signal yuboradi"""
    try:
        logger.info("📊 XAU/USD tahlil boshlanmoqda...")
        message = await get_xauusd_analysis(ALPHA_VANTAGE_KEY, GROQ_API_KEY)
        await bot.send_message(
            chat_id=TELEGRAM_CHANNEL_ID,
            text=message,
            parse_mode='HTML'
        )
        logger.info("✅ Signal muvaffaqiyatli yuborildi")
    except Exception as e:
        logger.error(f"❌ Xatolik: {e}")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 <b>XAU/USD Signal Boti</b>\n\n"
        "Buyruqlar:\n"
        "/signal - Hozirgi signal\n"
        "/status - Bot holati\n"
        f"/interval - Har {SIGNAL_INTERVAL_HOURS} soatda avtomatik signal",
        parse_mode='HTML'
    )

async def signal_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("⏳ Tahlil qilinmoqda, kuting...")
    try:
        message = await get_xauusd_analysis(ALPHA_VANTAGE_KEY, GROQ_API_KEY)
        await update.message.reply_text(message, parse_mode='HTML')
    except Exception as e:
        await update.message.reply_text(f"❌ Xatolik: {e}")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    await update.message.reply_text(
        f"✅ <b>Bot ishlayapti</b>\n"
        f"🕐 Vaqt: {now}\n"
        f"📡 Kanal: {TELEGRAM_CHANNEL_ID}\n"
        f"⏱️ Signal intervali: har {SIGNAL_INTERVAL_HOURS} soatda",
        parse_mode='HTML'
    )

def main():
    app = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("signal", signal_command))
    app.add_handler(CommandHandler("status", status_command))

    # Scheduler - avtomatik signal
    scheduler = AsyncIOScheduler()
    scheduler.add_job(
        send_signal_to_channel,
        'interval',
        hours=SIGNAL_INTERVAL_HOURS,
        args=[app.bot],
        id='auto_signal',
        next_run_time=datetime.now()  # Boshlanganda darhol birinchi signal
    )
    scheduler.start()
    logger.info(f"🚀 Bot ishga tushdi! Har {SIGNAL_INTERVAL_HOURS} soatda signal yuboriladi.")

    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
