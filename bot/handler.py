"""WhatsApp webhook message handler — parses payloads, routes to conversation engine."""

from __future__ import annotations

import logging
from typing import Any

from bot.conversation import process_message
from models.client_request import ConversationState, Session
from services import whatsapp
from services.pdf_generator import generate_pdf
from services.email_sender import send_report_email
from storage.session_store import session_store
from config import settings

logger = logging.getLogger(__name__)

# Simple in-memory set for message deduplication
_processed_messages: set[str] = set()
_MAX_DEDUP_SIZE = 10000


def _extract_message(body: dict[str, Any]) -> dict[str, Any] | None:
    """Extract the first message from a WhatsApp webhook payload."""
    try:
        entry = body.get("entry", [])
        if not entry:
            return None
        changes = entry[0].get("changes", [])
        if not changes:
            return None
        value = changes[0].get("value", {})
        messages = value.get("messages", [])
        if not messages:
            return None
        return messages[0]
    except (IndexError, KeyError):
        return None


def _parse_message(message: dict[str, Any]) -> tuple[str, str, str, str]:
    """
    Parse a WhatsApp message into (phone, message_id, input_text, input_type).

    input_type is one of: "text", "button_reply", "list_reply"
    """
    phone = message.get("from", "")
    message_id = message.get("id", "")
    msg_type = message.get("type", "")

    if msg_type == "text":
        return phone, message_id, message["text"]["body"], "text"
    elif msg_type == "interactive":
        interactive = message.get("interactive", {})
        itype = interactive.get("type", "")
        if itype == "button_reply":
            reply = interactive["button_reply"]
            return phone, message_id, reply["id"], "button_reply"
        elif itype == "list_reply":
            reply = interactive["list_reply"]
            return phone, message_id, reply["id"], "list_reply"
    elif msg_type == "button":
        # Template button response
        btn = message.get("button", {})
        return phone, message_id, btn.get("payload", btn.get("text", "")), "button_reply"

    # Unsupported message type (image, audio, etc.) — treat as empty text
    return phone, message_id, "", "text"


async def process_webhook(body: dict[str, Any]) -> None:
    """Process an incoming WhatsApp webhook event."""
    message = _extract_message(body)
    if not message:
        return

    phone, message_id, user_input, input_type = _parse_message(message)
    if not phone or not message_id:
        return

    # Deduplication
    if message_id in _processed_messages:
        logger.debug("Duplicate message %s, skipping", message_id)
        return
    _processed_messages.add(message_id)
    if len(_processed_messages) > _MAX_DEDUP_SIZE:
        # Evict oldest half (set doesn't preserve order, but this is good enough)
        to_remove = list(_processed_messages)[:_MAX_DEDUP_SIZE // 2]
        for mid in to_remove:
            _processed_messages.discard(mid)

    # Mark as read
    await whatsapp.mark_as_read(message_id)

    # Load or create session
    session = await session_store.get(phone)
    if not session:
        session = Session(phone=phone)

    # Process through state machine
    responses = await process_message(session, user_input, input_type)

    # Send response messages
    for template in responses:
        await whatsapp.send_template(phone, template)

    # Check if conversation just completed
    if session.state == ConversationState.COMPLETED:
        await _handle_completion(session)

    # Save session
    await session_store.save(session)


async def _handle_completion(session: Session) -> None:
    """Generate PDF and send to manager via WhatsApp and email."""
    try:
        pdf_bytes = generate_pdf(session)

        # Send PDF to manager via WhatsApp
        if settings.manager_whatsapp_number:
            media_id = await whatsapp.upload_media(pdf_bytes)
            client_name = session.data.get("name", "Клиент")
            await whatsapp.send_document(
                settings.manager_whatsapp_number,
                media_id,
                f"Заявка_{client_name}.pdf",
                f"Новая заявка от {client_name}",
            )

        # Send PDF to manager via email
        if settings.manager_email and settings.smtp_user:
            await send_report_email(session, pdf_bytes)

    except Exception:
        logger.exception("Failed to deliver report for %s", session.phone)
