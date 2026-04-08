"""FastAPI webhook server for WhatsApp Cloud API."""

import logging
import os

from fastapi import BackgroundTasks, FastAPI, Query, Request
from fastapi.responses import PlainTextResponse

from bot.handler import process_webhook
from config import settings
from storage.session_store import session_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(title="WhatsApp Ad Agency Bot")


@app.on_event("startup")
async def startup():
    """Initialize database on startup."""
    await session_store.init()
    logger.info("Bot started. Webhook ready.")


@app.get("/webhook")
async def webhook_verify(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
):
    """Meta webhook verification endpoint."""
    if hub_mode == "subscribe" and hub_verify_token == settings.webhook_verify_token:
        logger.info("Webhook verified successfully")
        return PlainTextResponse(content=hub_challenge)
    logger.warning("Webhook verification failed: mode=%s", hub_mode)
    return PlainTextResponse(content="Verification failed", status_code=403)


@app.post("/webhook")
async def webhook_receive(request: Request, background_tasks: BackgroundTasks):
    """Receive WhatsApp messages. Returns 200 immediately, processes in background."""
    body = await request.json()
    background_tasks.add_task(process_webhook, body)
    return {"status": "ok"}


@app.get("/health")
async def health():
    """Health check for Railway."""
    return {"status": "healthy"}
