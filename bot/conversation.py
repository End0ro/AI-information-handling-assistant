"""Conversation state machine — data-driven transitions for all 4 categories."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable

from bot import messages as msg
from bot.messages import MessageTemplate
from models.client_request import Category, ConversationState as S, Session

logger = logging.getLogger(__name__)


@dataclass
class Transition:
    """Defines what happens at a given state."""

    field: str  # data field to store the user's answer
    message: MessageTemplate  # message to send AFTER storing (i.e. the next question)
    next_state: S  # state to move to
    # For branching after category selection:
    next_state_map: dict[str, S] | None = None
    # Message to send after storing, but BEFORE the next question (e.g. category-specific first Q)
    branch_messages: dict[str, MessageTemplate] | None = None


# The first question's message for each category (sent right after design question)
CATEGORY_FIRST_MESSAGES: dict[Category, MessageTemplate] = {
    Category.OUTDOOR: msg.OUTDOOR_ASK_ADDRESS,
    Category.INTERIOR: msg.INTERIOR_ASK_ADDRESS,
    Category.PRINT: msg.PRINT_ASK_PRODUCT,
    Category.SOUVENIR: msg.SOUVENIR_ASK_PRODUCT,
}

CATEGORY_FIRST_STATES: dict[Category, S] = {
    Category.OUTDOOR: S.OUTDOOR_ADDRESS,
    Category.INTERIOR: S.INTERIOR_ADDRESS,
    Category.PRINT: S.PRINT_PRODUCT,
    Category.SOUVENIR: S.SOUVENIR_PRODUCT,
}

# Map category selection IDs to Category enum
CATEGORY_MAP: dict[str, Category] = {
    "outdoor": Category.OUTDOOR,
    "interior": Category.INTERIOR,
    "print": Category.PRINT,
    "souvenir": Category.SOUVENIR,
}

# Valid option IDs for states that use buttons/lists
VALID_OPTIONS: dict[S, set[str]] = {
    S.AWAITING_CATEGORY: {"outdoor", "interior", "print", "souvenir"},
    S.AWAITING_DESIGN: {"yes", "no", "partial"},
    S.OUTDOOR_OBJECT_TYPE: {"store", "office", "mall", "other"},
    S.OUTDOOR_PRODUCT: {"sign", "decoration", "navigation", "other"},
    S.OUTDOOR_MEASUREMENT: {"yes", "no"},
    S.INTERIOR_OBJECT_TYPE: {"store", "office", "mall", "restaurant", "other"},
    S.INTERIOR_PRODUCT: {"sign", "decoration", "navigation", "stands", "other"},
    S.INTERIOR_MEASUREMENT: {"yes", "no"},
    S.PRINT_PRODUCT: {"cards", "brochures", "flyers", "menus", "other"},
    S.SOUVENIR_PRODUCT: {"tshirts", "caps", "pens", "bags", "other"},
}

# State transition table
# Each entry: current_state -> (field_to_store, next_message, next_state)
TRANSITIONS: dict[S, Transition] = {
    # --- Common ---
    S.AWAITING_DEADLINE: Transition(
        field="deadline",
        message=msg.ASK_DESIGN,
        next_state=S.AWAITING_DESIGN,
    ),
    # AWAITING_DESIGN is handled specially (branches by category)

    # --- Outdoor ---
    S.OUTDOOR_ADDRESS: Transition(
        field="address",
        message=msg.OUTDOOR_ASK_OBJECT_TYPE,
        next_state=S.OUTDOOR_OBJECT_TYPE,
    ),
    S.OUTDOOR_OBJECT_TYPE: Transition(
        field="object_type",
        message=msg.OUTDOOR_ASK_PRODUCT,
        next_state=S.OUTDOOR_PRODUCT,
    ),
    S.OUTDOOR_PRODUCT: Transition(
        field="product",
        message=msg.OUTDOOR_ASK_MEASUREMENT,
        next_state=S.OUTDOOR_MEASUREMENT,
    ),
    S.OUTDOOR_MEASUREMENT: Transition(
        field="measurement",
        message=msg.OUTDOOR_ASK_NOTES,
        next_state=S.OUTDOOR_NOTES,
    ),
    S.OUTDOOR_NOTES: Transition(
        field="notes",
        message=msg.ASK_NAME,
        next_state=S.AWAITING_NAME,
    ),

    # --- Interior ---
    S.INTERIOR_ADDRESS: Transition(
        field="address",
        message=msg.INTERIOR_ASK_OBJECT_TYPE,
        next_state=S.INTERIOR_OBJECT_TYPE,
    ),
    S.INTERIOR_OBJECT_TYPE: Transition(
        field="object_type",
        message=msg.INTERIOR_ASK_PRODUCT,
        next_state=S.INTERIOR_PRODUCT,
    ),
    S.INTERIOR_PRODUCT: Transition(
        field="product",
        message=msg.INTERIOR_ASK_MEASUREMENT,
        next_state=S.INTERIOR_MEASUREMENT,
    ),
    S.INTERIOR_MEASUREMENT: Transition(
        field="measurement",
        message=msg.INTERIOR_ASK_NOTES,
        next_state=S.INTERIOR_NOTES,
    ),
    S.INTERIOR_NOTES: Transition(
        field="notes",
        message=msg.ASK_NAME,
        next_state=S.AWAITING_NAME,
    ),

    # --- Printing ---
    S.PRINT_PRODUCT: Transition(
        field="product",
        message=msg.PRINT_ASK_QUANTITY,
        next_state=S.PRINT_QUANTITY,
    ),
    S.PRINT_QUANTITY: Transition(
        field="quantity",
        message=msg.PRINT_ASK_NOTES,
        next_state=S.PRINT_NOTES,
    ),
    S.PRINT_NOTES: Transition(
        field="notes",
        message=msg.ASK_NAME,
        next_state=S.AWAITING_NAME,
    ),

    # --- Souvenirs ---
    S.SOUVENIR_PRODUCT: Transition(
        field="product",
        message=msg.SOUVENIR_ASK_PRODUCT,  # will be replaced — this is the next Q
        next_state=S.SOUVENIR_QUANTITY,
    ),
    S.SOUVENIR_QUANTITY: Transition(
        field="quantity",
        message=msg.SOUVENIR_ASK_NOTES,
        next_state=S.SOUVENIR_NOTES,
    ),
    S.SOUVENIR_NOTES: Transition(
        field="notes",
        message=msg.ASK_NAME,
        next_state=S.AWAITING_NAME,
    ),

    # --- Contact ---
    S.AWAITING_NAME: Transition(
        field="name",
        message=msg.ASK_PHONE,
        next_state=S.AWAITING_PHONE,
    ),
    S.AWAITING_PHONE: Transition(
        field="phone_contact",
        message=msg.ASK_COMPANY,
        next_state=S.AWAITING_COMPANY,
    ),
    S.AWAITING_COMPANY: Transition(
        field="company",
        message=msg.COMPLETION,
        next_state=S.COMPLETED,
    ),
}

# Fix SOUVENIR_PRODUCT next message (should be quantity, not itself)
TRANSITIONS[S.SOUVENIR_PRODUCT] = Transition(
    field="product",
    message=msg.SOUVENIR_ASK_QUANTITY,
    next_state=S.SOUVENIR_QUANTITY,
)

# Messages to re-send when input is invalid for a given state
STATE_MESSAGES: dict[S, MessageTemplate] = {
    S.AWAITING_CATEGORY: msg.GREETING,
    S.AWAITING_DEADLINE: msg.ASK_DEADLINE,
    S.AWAITING_DESIGN: msg.ASK_DESIGN,
    S.OUTDOOR_ADDRESS: msg.OUTDOOR_ASK_ADDRESS,
    S.OUTDOOR_OBJECT_TYPE: msg.OUTDOOR_ASK_OBJECT_TYPE,
    S.OUTDOOR_PRODUCT: msg.OUTDOOR_ASK_PRODUCT,
    S.OUTDOOR_MEASUREMENT: msg.OUTDOOR_ASK_MEASUREMENT,
    S.OUTDOOR_NOTES: msg.OUTDOOR_ASK_NOTES,
    S.INTERIOR_ADDRESS: msg.INTERIOR_ASK_ADDRESS,
    S.INTERIOR_OBJECT_TYPE: msg.INTERIOR_ASK_OBJECT_TYPE,
    S.INTERIOR_PRODUCT: msg.INTERIOR_ASK_PRODUCT,
    S.INTERIOR_MEASUREMENT: msg.INTERIOR_ASK_MEASUREMENT,
    S.INTERIOR_NOTES: msg.INTERIOR_ASK_NOTES,
    S.PRINT_PRODUCT: msg.PRINT_ASK_PRODUCT,
    S.PRINT_QUANTITY: msg.PRINT_ASK_QUANTITY,
    S.PRINT_NOTES: msg.PRINT_ASK_NOTES,
    S.SOUVENIR_PRODUCT: msg.SOUVENIR_ASK_PRODUCT,
    S.SOUVENIR_QUANTITY: msg.SOUVENIR_ASK_QUANTITY,
    S.SOUVENIR_NOTES: msg.SOUVENIR_ASK_NOTES,
    S.AWAITING_NAME: msg.ASK_NAME,
    S.AWAITING_PHONE: msg.ASK_PHONE,
    S.AWAITING_COMPANY: msg.ASK_COMPANY,
}

RESTART_KEYWORDS = {"начать", "заново", "начать заново", "restart", "сначала"}


async def process_message(
    session: Session, user_input: str, input_type: str
) -> list[MessageTemplate]:
    """
    Process a user message and advance the state machine.

    Args:
        session: Current conversation session (mutated in place).
        user_input: The text or button/list reply ID from the user.
        input_type: "text", "button_reply", or "list_reply".

    Returns:
        List of MessageTemplates to send back to the user.
    """
    # Check restart keywords
    if user_input.lower().strip() in RESTART_KEYWORDS:
        session.state = S.AWAITING_CATEGORY
        session.category = None
        session.data = {}
        session.awaiting_free_text_for = None
        session.return_state = None
        return [msg.RESTART_CONFIRM, msg.GREETING]

    state = session.state

    # --- START: send greeting ---
    if state == S.START:
        session.state = S.AWAITING_CATEGORY
        return [msg.GREETING]

    # --- Handle "Другое" free-text follow-up ---
    if state == S.AWAITING_OTHER_TEXT:
        if input_type == "text" and user_input.strip():
            session.set_field(session.awaiting_free_text_for, user_input.strip())
            # Return to the state we came from and advance
            return_state = session.return_state
            session.awaiting_free_text_for = None
            session.return_state = None
            # Look up the transition for the state we were at
            if return_state and return_state in TRANSITIONS:
                tr = TRANSITIONS[return_state]
                session.state = tr.next_state
                return [tr.message]
        return [msg.ASK_OTHER_DETAIL]

    # --- AWAITING_CATEGORY: special handling for branching ---
    if state == S.AWAITING_CATEGORY:
        option_id = user_input.lower().strip()
        if option_id not in VALID_OPTIONS[S.AWAITING_CATEGORY]:
            return [msg.INVALID_INPUT, msg.GREETING]
        category = CATEGORY_MAP[option_id]
        session.category = category
        session.set_field("category", option_id)
        session.state = S.AWAITING_DEADLINE
        return [msg.ASK_DEADLINE]

    # --- AWAITING_DESIGN: special handling (branches to category-specific flow) ---
    if state == S.AWAITING_DESIGN:
        option_id = user_input.lower().strip()
        if option_id not in VALID_OPTIONS[S.AWAITING_DESIGN]:
            return [msg.INVALID_INPUT, msg.ASK_DESIGN]
        session.set_field("design", option_id)
        # Branch to category-specific first question
        cat = session.category
        if cat and cat in CATEGORY_FIRST_STATES:
            session.state = CATEGORY_FIRST_STATES[cat]
            return [CATEGORY_FIRST_MESSAGES[cat]]
        # Fallback (shouldn't happen)
        session.state = S.AWAITING_NAME
        return [msg.ASK_NAME]

    # --- Standard transition states ---
    if state in TRANSITIONS:
        tr = TRANSITIONS[state]
        valid = VALID_OPTIONS.get(state)

        # For button/list states, validate the input
        if valid is not None:
            option_id = user_input.lower().strip()
            if option_id not in valid:
                # Invalid selection — re-send the current question
                current_msg = STATE_MESSAGES.get(state)
                return [msg.INVALID_INPUT] + ([current_msg] if current_msg else [])

            # Check if "other" was selected — ask for free text
            if option_id == "other":
                session.awaiting_free_text_for = tr.field
                session.return_state = state
                session.state = S.AWAITING_OTHER_TEXT
                return [msg.ASK_OTHER_DETAIL]

            session.set_field(tr.field, option_id)
        else:
            # Free text input
            text = user_input.strip()
            # Handle skip for TEXT_WITH_SKIP fields
            if text.lower() in ("пропустить", "skip") or user_input == "skip":
                session.set_field(tr.field, "")
            elif text:
                session.set_field(tr.field, text)
            else:
                # Empty text — re-ask
                current_msg = STATE_MESSAGES.get(state)
                return [current_msg] if current_msg else []

        session.state = tr.next_state
        return [tr.message]

    # --- COMPLETED: if they message again after completion ---
    if state == S.COMPLETED:
        session.state = S.AWAITING_CATEGORY
        session.category = None
        session.data = {}
        return [msg.GREETING]

    # Fallback
    logger.warning("Unhandled state: %s", state)
    return [msg.GREETING]
