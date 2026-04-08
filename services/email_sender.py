"""Email delivery of PDF reports via SMTP."""

from __future__ import annotations

import logging
from email.message import EmailMessage

import aiosmtplib

from config import settings
from models.client_request import CATEGORY_NAMES, Session

logger = logging.getLogger(__name__)


async def send_report_email(session: Session, pdf_bytes: bytes) -> None:
    """Send PDF report to manager via email."""
    data = session.data
    client_name = data.get("name", "Клиент")
    category_name = CATEGORY_NAMES.get(session.category, "Реклама") if session.category else "Реклама"

    subject = f"Новая заявка: {category_name} — {client_name}"

    # Plain-text summary
    body_lines = [
        f"Новая заявка от клиента.",
        f"",
        f"Категория: {category_name}",
        f"Имя: {client_name}",
        f"Телефон: {data.get('phone_contact', '—')}",
        f"Компания: {data.get('company', '—') or '—'}",
        f"Сроки: {data.get('deadline', '—')}",
        f"",
        f"Подробности — в прикреплённом PDF.",
    ]
    body = "\n".join(body_lines)

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = settings.smtp_user
    msg["To"] = settings.manager_email
    msg.set_content(body)

    msg.add_attachment(
        pdf_bytes,
        maintype="application",
        subtype="pdf",
        filename=f"Заявка_{client_name}.pdf",
    )

    try:
        await aiosmtplib.send(
            msg,
            hostname=settings.smtp_host,
            port=settings.smtp_port,
            username=settings.smtp_user,
            password=settings.smtp_password,
            use_tls=settings.smtp_port == 465,
            start_tls=settings.smtp_port == 587,
        )
        logger.info("Report email sent to %s", settings.manager_email)
    except Exception:
        logger.exception("Failed to send email to %s", settings.manager_email)
