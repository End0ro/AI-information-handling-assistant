"""Telegram message handler — routes updates to the conversation state machine."""

from __future__ import annotations

import logging

from telegram import Bot, Update
from telegram.ext import ContextTypes

from bot.conversation import process_message
from models.client_request import ConversationState, Session
from services import telegram as tg
from services.pdf_generator import generate_pdf
from services.email_sender import send_report_email
from storage.session_store import session_store
from config import settings

logger = logging.getLogger(__name__)


async def handle_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle /start command — send greeting with category buttons."""
    chat_id = update.effective_chat.id
    bot = context.bot

    # Create or reset session
    session = Session(chat_id=chat_id)
    responses = await process_message(session, "/start", "text")

    for template in responses:
        await tg.send_template(bot, chat_id, template)

    await session_store.save(session)


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline keyboard button presses (callback queries)."""
    query = update.callback_query
    await query.answer()  # Acknowledge the callback to remove loading state

    chat_id = update.effective_chat.id
    bot = context.bot
    callback_data = query.data

    # Load session
    session = await session_store.get(chat_id)
    if not session:
        session = Session(chat_id=chat_id)

    # Process through state machine
    responses = await process_message(session, callback_data, "button_reply")

    for template in responses:
        await tg.send_template(bot, chat_id, template)

    # Check if conversation just completed
    if session.state == ConversationState.COMPLETED:
        await _handle_completion(chat_id, session, bot)

    await session_store.save(session)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle free text messages."""
    chat_id = update.effective_chat.id
    bot = context.bot
    text = update.message.text or ""

    # Load session
    session = await session_store.get(chat_id)
    if not session:
        session = Session(chat_id=chat_id)
        # New user sent text without /start — treat as start
        responses = await process_message(session, text, "text")
        for template in responses:
            await tg.send_template(bot, chat_id, template)
        await session_store.save(session)
        return

    # Process through state machine
    responses = await process_message(session, text, "text")

    for template in responses:
        await tg.send_template(bot, chat_id, template)

    # Check if conversation just completed
    if session.state == ConversationState.COMPLETED:
        await _handle_completion(chat_id, session, bot)

    await session_store.save(session)


async def _handle_completion(chat_id: int, session: Session, bot: Bot) -> None:
    """Generate PDF and send to manager via Telegram and email."""
    try:
        pdf_bytes = generate_pdf(session)
        client_name = session.data.get("name", "Клиент")

        # Send PDF to manager via Telegram
        if settings.manager_telegram_chat_id:
            await tg.send_document(
                bot,
                settings.manager_telegram_chat_id,
                pdf_bytes,
                f"Заявка_{client_name}.pdf",
                f"Новая заявка от {client_name}",
            )

        # Send PDF to manager via email
        if settings.manager_email and settings.smtp_user:
            await send_report_email(session, pdf_bytes)

    except Exception:
        logger.exception("Failed to deliver report for chat_id=%s", chat_id)
