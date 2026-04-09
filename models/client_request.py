from __future__ import annotations

import json
from datetime import datetime
from enum import Enum, auto
from typing import Any

from pydantic import BaseModel, Field


class ConversationState(str, Enum):
    """All possible states in the conversation flow."""

    # Entry
    START = "start"

    # Common flow
    AWAITING_CATEGORY = "awaiting_category"
    AWAITING_DEADLINE = "awaiting_deadline"
    AWAITING_DESIGN = "awaiting_design"

    # Outdoor advertising
    OUTDOOR_ADDRESS = "outdoor_address"
    OUTDOOR_OBJECT_TYPE = "outdoor_object_type"
    OUTDOOR_PRODUCT = "outdoor_product"
    OUTDOOR_MEASUREMENT = "outdoor_measurement"
    OUTDOOR_NOTES = "outdoor_notes"

    # Interior advertising
    INTERIOR_ADDRESS = "interior_address"
    INTERIOR_OBJECT_TYPE = "interior_object_type"
    INTERIOR_PRODUCT = "interior_product"
    INTERIOR_MEASUREMENT = "interior_measurement"
    INTERIOR_NOTES = "interior_notes"

    # Printing / Polygraphy
    PRINT_PRODUCT = "print_product"
    PRINT_QUANTITY = "print_quantity"
    PRINT_NOTES = "print_notes"

    # Souvenir products
    SOUVENIR_PRODUCT = "souvenir_product"
    SOUVENIR_QUANTITY = "souvenir_quantity"
    SOUVENIR_NOTES = "souvenir_notes"

    # Contact info
    AWAITING_NAME = "awaiting_name"
    AWAITING_PHONE = "awaiting_phone"
    AWAITING_COMPANY = "awaiting_company"

    # Terminal
    COMPLETED = "completed"

    # Special: waiting for free-text after "Другое" selection
    AWAITING_OTHER_TEXT = "awaiting_other_text"


class Category(str, Enum):
    OUTDOOR = "outdoor"
    INTERIOR = "interior"
    PRINT = "print"
    SOUVENIR = "souvenir"


CATEGORY_NAMES = {
    Category.OUTDOOR: "Наружная реклама",
    Category.INTERIOR: "Интерьерная реклама",
    Category.PRINT: "Полиграфия",
    Category.SOUVENIR: "Сувенирная продукция",
}


class Session(BaseModel):
    """Conversation session for a single user."""

    chat_id: int
    state: ConversationState = ConversationState.START
    category: Category | None = None
    data: dict[str, Any] = Field(default_factory=dict)
    awaiting_free_text_for: str | None = None  # field name when waiting for "Другое" text
    return_state: ConversationState | None = None  # state to return to after free text
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    def set_field(self, key: str, value: str) -> None:
        self.data[key] = value
        self.updated_at = datetime.utcnow()

    def to_db_row(self) -> tuple[int, str, str | None, str, str | None, str | None, str, str]:
        return (
            self.chat_id,
            self.state.value,
            self.category.value if self.category else None,
            json.dumps(self.data, ensure_ascii=False),
            self.awaiting_free_text_for,
            self.return_state.value if self.return_state else None,
            self.created_at.isoformat(),
            self.updated_at.isoformat(),
        )

    @classmethod
    def from_db_row(cls, row: tuple) -> Session:
        chat_id, state, category, data_json, free_text_for, return_state, created, updated = row
        return cls(
            chat_id=chat_id,
            state=ConversationState(state),
            category=Category(category) if category else None,
            data=json.loads(data_json),
            awaiting_free_text_for=free_text_for,
            return_state=ConversationState(return_state) if return_state else None,
            created_at=datetime.fromisoformat(created),
            updated_at=datetime.fromisoformat(updated),
        )
