"""Telegram bot entry point — polling mode."""

import asyncio
import logging
import os
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

from bot.handler import handle_callback, handle_start, handle_text
from config import settings
from storage.session_store import session_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def log_message(self, format, *args):
        pass  # Suppress request logs


def start_health_server() -> None:
    """Start a minimal HTTP server for Railway health checks."""
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    logger.info("Health-check server listening on port %s", port)


async def post_init(application: Application) -> None:
    """Initialize database after the application starts."""
    await session_store.init()
    logger.info("Database initialized. Bot is ready.")


def _validate_token(token: str) -> bool:
    """Basic format check for a Telegram bot token (BOT_ID:HASH)."""
    parts = token.split(":")
    if len(parts) != 2:
        return False
    bot_id, hash_part = parts
    return bot_id.isdigit() and len(hash_part) >= 35


def main() -> None:
    """Start the bot with polling."""
    if not settings.telegram_bot_token:
        logger.error("TELEGRAM_BOT_TOKEN is not set. Exiting.")
        return

    if not _validate_token(settings.telegram_bot_token):
        logger.error(
            "TELEGRAM_BOT_TOKEN looks malformed (expected format: "
            "'<numeric_id>:<35-char-hash>'). The token may be truncated "
            "or corrupted. Please get a fresh token from @BotFather."
        )
        return

    # Railway requires a port binding — start a minimal health-check server
    start_health_server()

    app = (
        Application.builder()
        .token(settings.telegram_bot_token)
        .post_init(post_init)
        .build()
    )

    # Register handlers
    app.add_handler(CommandHandler("start", handle_start))
    app.add_handler(CallbackQueryHandler(handle_callback))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logger.info("Starting bot in polling mode...")
    app.run_polling()


if __name__ == "__main__":
    main()
