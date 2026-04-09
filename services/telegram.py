"""Telegram Bot API helpers for sending messages with InlineKeyboards."""

from __future__ import annotations

import io
import logging

from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup

from bot.messages import MessageTemplate, MessageType, Option

logger = logging.getLogger(__name__)


def _build_keyboard(options: list[Option]) -> InlineKeyboardMarkup:
    """Build an InlineKeyboardMarkup from a list of Options (one button per row)."""
    buttons = [
        [InlineKeyboardButton(text=opt.title, callback_data=opt.id)]
        for opt in options
    ]
    return InlineKeyboardMarkup(buttons)


async def send_text(bot: Bot, chat_id: int, text: str) -> None:
    """Send a plain text message."""
    await bot.send_message(chat_id=chat_id, text=text)


async def send_buttons(bot: Bot, chat_id: int, text: str, options: list[Option]) -> None:
    """Send a text message with inline keyboard buttons."""
    keyboard = _build_keyboard(options)
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)


async def send_text_with_skip(bot: Bot, chat_id: int, text: str) -> None:
    """Send a text message with a single 'Skip' inline button."""
    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton(text="Пропустить", callback_data="skip")]
    ])
    await bot.send_message(chat_id=chat_id, text=text, reply_markup=keyboard)


async def send_template(bot: Bot, chat_id: int, template: MessageTemplate) -> None:
    """Send a message based on a MessageTemplate."""
    if template.msg_type == MessageType.TEXT:
        await send_text(bot, chat_id, template.text)
    elif template.msg_type == MessageType.BUTTONS:
        await send_buttons(bot, chat_id, template.text, template.options)
    elif template.msg_type == MessageType.TEXT_WITH_SKIP:
        await send_text_with_skip(bot, chat_id, template.text)


async def send_document(
    bot: Bot, chat_id: int, pdf_bytes: bytes, filename: str, caption: str = ""
) -> None:
    """Send a PDF document."""
    await bot.send_document(
        chat_id=chat_id,
        document=io.BytesIO(pdf_bytes),
        filename=filename,
        caption=caption or None,
    )
