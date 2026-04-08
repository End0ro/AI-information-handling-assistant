import os
from datetime import datetime, timedelta

import aiosqlite

from config import settings
from models.client_request import Session, ConversationState

CREATE_TABLE = """
CREATE TABLE IF NOT EXISTS sessions (
    phone TEXT PRIMARY KEY,
    state TEXT NOT NULL,
    category TEXT,
    data TEXT NOT NULL DEFAULT '{}',
    awaiting_free_text_for TEXT,
    return_state TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)
"""


class SessionStore:
    def __init__(self, db_path: str | None = None):
        self.db_path = db_path or settings.database_path

    async def init(self) -> None:
        os.makedirs(os.path.dirname(self.db_path) or ".", exist_ok=True)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(CREATE_TABLE)
            await db.commit()

    async def get(self, phone: str) -> Session | None:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT phone, state, category, data, awaiting_free_text_for, "
                "return_state, created_at, updated_at FROM sessions WHERE phone = ?",
                (phone,),
            )
            row = await cursor.fetchone()
            if not row:
                return None

            session = Session.from_db_row(row)

            # Check timeout
            timeout = timedelta(minutes=settings.session_timeout_minutes)
            if datetime.utcnow() - session.updated_at > timeout:
                await self.delete(phone)
                return None

            return session

    async def save(self, session: Session) -> None:
        session.updated_at = datetime.utcnow()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO sessions "
                "(phone, state, category, data, awaiting_free_text_for, "
                "return_state, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                session.to_db_row(),
            )
            await db.commit()

    async def delete(self, phone: str) -> None:
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM sessions WHERE phone = ?", (phone,))
            await db.commit()


session_store = SessionStore()
