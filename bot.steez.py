# bot.py
import os
import time
import signal
import sys
import logging
from datetime import datetime
from collections import defaultdict
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from track_lp import get_lp_balance_async

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_SECONDS", "25"))

# Per-user rate limiting
user_last_call = defaultdict(float)

# Setup logging
os.makedirs("logs", exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("logs/errors.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def log_error(error_msg: str, user_id: int = None):
    """Log errors to file with timestamp"""
    timestamp = datetime.now().isoformat()
    user_info = f"User: {user_id}" if user_id else "Unknown user"
    # Use list join instead of concatenation
    log_parts = [timestamp, " - ", user_info, " - ", error_msg, "\n"]
    log_entry = "".join(log_parts)
    try:
        with open("logs/errors.log", "a") as f:
            f.write(log_entry)
    except Exception as e:
        logger.error(f"Failed to write to error log: {e}")

async def balance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /balance command"""
    # Validate update has message
    if not update.message:
        return
    
    user_id = update.effective_user.id
    now = time.time()
    
    # Per-user rate limiting
    if now - user_last_call[user_id] < COOLDOWN_SECONDS:
        remaining = int(COOLDOWN_SECONDS - (now - user_last_call[user_id]))
        await update.message.reply_text(f"Chill bro, wait {remaining} seconds")
        return
    
    try:
        await update.message.reply_text("Fetching your Velodrome V3 LP…")

        data = await get_lp_balance_async()

        if "error" in data:
            error_msg = data["error"]
            log_error(f"LP fetch error: {error_msg}", user_id)
            await update.message.reply_text(f"Error: {error_msg}")
            return
        
        # Only update rate limit timestamp on success
        user_last_call[user_id] = now
        
        # Build token list, excluding metadata keys
        tokens = []
        for k, v in data.items():
            if k not in ["USD_value", "TVL", "error"]:
                tokens.append(f"• {k}: `{v}`")
        
        # Build message parts
        msg_parts = ["Velodrome V3 LP"]
        if tokens:
            msg_parts.append("\n")
            msg_parts.append("\n".join(tokens))
        
        # Add USD value (use .get() to avoid KeyError)
        usd_value = data.get("USD_value", "0.00")
        msg_parts.append(f"\n\nTotal USD: `${usd_value}`")
        
        # Add TVL if available
        if "TVL" in data and data["TVL"]:
            msg_parts.append(f"\nPool TVL: `${data['TVL']}`")
        
        msg = "".join(msg_parts)
        await update.message.reply_text(msg, parse_mode="Markdown")
            
    except Exception as e:
        error_msg = f"Unexpected error in balance command: {str(e)}"
        log_error(error_msg, user_id)
        logger.exception("Error in balance command")
        await update.message.reply_text("An error occurred. Please try again later.")

app = None

def signal_handler(signum, frame):
    """Handle graceful shutdown"""
    logger.info("Received shutdown signal, shutting down gracefully...")
    if app:
        # Stop polling and shutdown properly
        try:
            app.stop()
            app.shutdown()
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
    sys.exit(0)

def main():
    global app
    
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN missing!")
        print("TELEGRAM_TOKEN missing!")
        return
    
    # Setup signal handlers for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    app.add_handler(CommandHandler("balance", balance))
    
    logger.info(f"The Watcher is alive – /balance to check LP (cooldown: {COOLDOWN_SECONDS}s)")
    print("The Watcher is alive – /balance to check LP")
    
    try:
        app.run_polling(drop_pending_updates=True)
    except Exception as e:
        logger.exception("Fatal error in main loop")
        raise

if __name__ == "__main__":
    main()
