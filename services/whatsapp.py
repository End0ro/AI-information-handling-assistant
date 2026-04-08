"""WhatsApp Cloud API client for sending messages."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from config import settings
from bot.messages import MessageTemplate, MessageType, Option

logger = logging.getLogger(__name__)

API_BASE = "https://graph.facebook.com/v21.0"


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {settings.whatsapp_token}",
        "Content-Type": "application/json",
    }


def _messages_url() -> str:
    return f"{API_BASE}/{settings.whatsapp_phone_number_id}/messages"


def _media_url() -> str:
    return f"{API_BASE}/{settings.whatsapp_phone_number_id}/media"


async def _send(payload: dict[str, Any]) -> dict:
    """Send a message payload to WhatsApp API with retry."""
    async with httpx.AsyncClient(timeout=30) as client:
        for attempt in range(3):
            try:
                resp = await client.post(
                    _messages_url(), headers=_headers(), json=payload
                )
                resp.raise_for_status()
                return resp.json()
            except httpx.HTTPError as e:
                logger.warning("WhatsApp API attempt %d failed: %s", attempt + 1, e)
                if attempt == 2:
                    raise
    return {}


async def send_text(to: str, text: str) -> dict:
    """Send a plain text message."""
    return await _send({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    })


async def send_buttons(to: str, text: str, buttons: list[Option]) -> dict:
    """Send an interactive reply-button message (max 3 buttons)."""
    return await _send({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": text},
            "action": {
                "buttons": [
                    {
                        "type": "reply",
                        "reply": {"id": btn.id, "title": btn.title[:20]},
                    }
                    for btn in buttons[:3]
                ]
            },
        },
    })


async def send_list(
    to: str, text: str, button_text: str, options: list[Option]
) -> dict:
    """Send an interactive list message (up to 10 rows)."""
    return await _send({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {"text": text},
            "action": {
                "button": button_text[:20],
                "sections": [
                    {
                        "title": "Варианты",
                        "rows": [
                            {
                                "id": opt.id,
                                "title": opt.title[:24],
                                "description": opt.description[:72] if opt.description else "",
                            }
                            for opt in options[:10]
                        ],
                    }
                ],
            },
        },
    })


async def send_text_with_skip(to: str, text: str) -> dict:
    """Send a text prompt with a 'Skip' button."""
    return await send_buttons(
        to,
        text,
        [Option(id="skip", title="Пропустить")],
    )


async def send_template(to: str, template: MessageTemplate) -> dict:
    """Send a message based on a MessageTemplate."""
    if template.msg_type == MessageType.TEXT:
        return await send_text(to, template.text)
    elif template.msg_type == MessageType.BUTTONS:
        return await send_buttons(to, template.text, template.options)
    elif template.msg_type == MessageType.LIST:
        return await send_list(
            to, template.text, template.list_button_text, template.options
        )
    elif template.msg_type == MessageType.TEXT_WITH_SKIP:
        return await send_text_with_skip(to, template.text)
    return {}


async def send_document(to: str, media_id: str, filename: str, caption: str = "") -> dict:
    """Send a document (PDF) by media ID."""
    payload: dict[str, Any] = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "document",
        "document": {
            "id": media_id,
            "filename": filename,
        },
    }
    if caption:
        payload["document"]["caption"] = caption
    return await _send(payload)


async def upload_media(file_bytes: bytes, mime_type: str = "application/pdf") -> str:
    """Upload media to WhatsApp and return the media ID."""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            _media_url(),
            headers={"Authorization": f"Bearer {settings.whatsapp_token}"},
            data={"messaging_product": "whatsapp", "type": mime_type},
            files={"file": ("report.pdf", file_bytes, mime_type)},
        )
        resp.raise_for_status()
        return resp.json()["id"]


async def mark_as_read(message_id: str) -> None:
    """Mark a message as read (blue ticks)."""
    try:
        await _send({
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id,
        })
    except Exception:
        logger.debug("Failed to mark message %s as read", message_id)
