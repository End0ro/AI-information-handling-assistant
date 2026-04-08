"""All Russian message templates for the WhatsApp bot.

Each message defines text, type (text/buttons/list), and options.
WhatsApp constraints: max 3 reply buttons (20 chars each), lists for 4+ options.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum


class MessageType(str, Enum):
    TEXT = "text"
    BUTTONS = "buttons"
    LIST = "list"
    TEXT_WITH_SKIP = "text_with_skip"


@dataclass
class Option:
    id: str
    title: str
    description: str = ""


@dataclass
class MessageTemplate:
    text: str
    msg_type: MessageType = MessageType.TEXT
    options: list[Option] = field(default_factory=list)
    list_button_text: str = "Выбрать"


# --- Greeting ---
GREETING = MessageTemplate(
    text=(
        "Здравствуйте! Мы — рекламное агентство.\n\n"
        "Какой тип рекламы вас интересует?"
    ),
    msg_type=MessageType.LIST,
    list_button_text="Выбрать категорию",
    options=[
        Option(id="outdoor", title="Наружная реклама"),
        Option(id="interior", title="Интерьерная реклама"),
        Option(id="print", title="Полиграфия"),
        Option(id="souvenir", title="Сувенирная продукция"),
    ],
)

# --- Base questions (all categories) ---
ASK_DEADLINE = MessageTemplate(
    text="Какие у вас сроки выполнения?",
)

ASK_DESIGN = MessageTemplate(
    text="У вас есть готовый дизайн/макет?",
    msg_type=MessageType.BUTTONS,
    options=[
        Option(id="yes", title="Да"),
        Option(id="no", title="Нужна разработка"),
        Option(id="partial", title="Частично готов"),
    ],
)

# --- Outdoor advertising (Наружная реклама) ---
OUTDOOR_ASK_ADDRESS = MessageTemplate(
    text="Укажите адрес или местоположение объекта:",
)

OUTDOOR_ASK_OBJECT_TYPE = MessageTemplate(
    text="Какой тип объекта?",
    msg_type=MessageType.LIST,
    list_button_text="Выбрать тип",
    options=[
        Option(id="store", title="Магазин"),
        Option(id="office", title="Офис"),
        Option(id="mall", title="ТЦ"),
        Option(id="other", title="Другое"),
    ],
)

OUTDOOR_ASK_PRODUCT = MessageTemplate(
    text="Что именно нужно?",
    msg_type=MessageType.LIST,
    list_button_text="Выбрать",
    options=[
        Option(id="sign", title="Вывеска"),
        Option(id="decoration", title="Оформление"),
        Option(id="navigation", title="Навигация"),
        Option(id="other", title="Другое"),
    ],
)

OUTDOOR_ASK_MEASUREMENT = MessageTemplate(
    text="Нужен ли выезд на замер?",
    msg_type=MessageType.BUTTONS,
    options=[
        Option(id="yes", title="Да"),
        Option(id="no", title="Нет"),
    ],
)

OUTDOOR_ASK_NOTES = MessageTemplate(
    text="Дополнительные пожелания?\n\nНапишите или нажмите «Пропустить».",
    msg_type=MessageType.TEXT_WITH_SKIP,
)

# --- Interior advertising (Интерьерная реклама) ---
INTERIOR_ASK_ADDRESS = MessageTemplate(
    text="Укажите адрес или местоположение объекта:",
)

INTERIOR_ASK_OBJECT_TYPE = MessageTemplate(
    text="Какой тип объекта?",
    msg_type=MessageType.LIST,
    list_button_text="Выбрать тип",
    options=[
        Option(id="store", title="Магазин"),
        Option(id="office", title="Офис"),
        Option(id="mall", title="ТЦ"),
        Option(id="restaurant", title="Ресторан"),
        Option(id="other", title="Другое"),
    ],
)

INTERIOR_ASK_PRODUCT = MessageTemplate(
    text="Что именно нужно?",
    msg_type=MessageType.LIST,
    list_button_text="Выбрать",
    options=[
        Option(id="sign", title="Вывеска"),
        Option(id="decoration", title="Оформление"),
        Option(id="navigation", title="Навигация"),
        Option(id="stands", title="Стенды"),
        Option(id="other", title="Другое"),
    ],
)

INTERIOR_ASK_MEASUREMENT = MessageTemplate(
    text="Нужен ли выезд на замер?",
    msg_type=MessageType.BUTTONS,
    options=[
        Option(id="yes", title="Да"),
        Option(id="no", title="Нет"),
    ],
)

INTERIOR_ASK_NOTES = MessageTemplate(
    text="Дополнительные пожелания?\n\nНапишите или нажмите «Пропустить».",
    msg_type=MessageType.TEXT_WITH_SKIP,
)

# --- Printing / Polygraphy (Полиграфия) ---
PRINT_ASK_PRODUCT = MessageTemplate(
    text="Какой продукт нужен?",
    msg_type=MessageType.LIST,
    list_button_text="Выбрать продукт",
    options=[
        Option(id="cards", title="Визитки"),
        Option(id="brochures", title="Буклеты"),
        Option(id="flyers", title="Флаеры"),
        Option(id="menus", title="Меню"),
        Option(id="other", title="Другое"),
    ],
)

PRINT_ASK_QUANTITY = MessageTemplate(
    text="Укажите тираж (количество):",
)

PRINT_ASK_NOTES = MessageTemplate(
    text="Дополнительные требования?\n\nНапишите или нажмите «Пропустить».",
    msg_type=MessageType.TEXT_WITH_SKIP,
)

# --- Souvenir products (Сувенирная продукция) ---
SOUVENIR_ASK_PRODUCT = MessageTemplate(
    text="Какой продукт нужен?",
    msg_type=MessageType.LIST,
    list_button_text="Выбрать продукт",
    options=[
        Option(id="tshirts", title="Футболки"),
        Option(id="caps", title="Кепки"),
        Option(id="pens", title="Ручки"),
        Option(id="bags", title="Сумки"),
        Option(id="other", title="Другое"),
    ],
)

SOUVENIR_ASK_QUANTITY = MessageTemplate(
    text="Укажите количество:",
)

SOUVENIR_ASK_NOTES = MessageTemplate(
    text="Детали брендирования?\n\nНапишите или нажмите «Пропустить».",
    msg_type=MessageType.TEXT_WITH_SKIP,
)

# --- Contact info ---
ASK_NAME = MessageTemplate(
    text="Как вас зовут?",
)

ASK_PHONE = MessageTemplate(
    text="Укажите номер телефона для связи:",
)

ASK_COMPANY = MessageTemplate(
    text="Название компании?\n\nНапишите или нажмите «Пропустить».",
    msg_type=MessageType.TEXT_WITH_SKIP,
)

# --- Completion ---
COMPLETION = MessageTemplate(
    text=(
        "Спасибо! Ваш запрос принят.\n\n"
        "Менеджер свяжется с вами в ближайшее время."
    ),
)

# --- Utility messages ---
ASK_OTHER_DETAIL = MessageTemplate(
    text="Пожалуйста, опишите подробнее:",
)

INVALID_INPUT = MessageTemplate(
    text="Пожалуйста, выберите один из предложенных вариантов.",
)

SESSION_EXPIRED = MessageTemplate(
    text="Ваша предыдущая сессия истекла. Давайте начнем заново!",
)

RESTART_CONFIRM = MessageTemplate(
    text="Хорошо, начнем заново!",
)

# --- Human-readable option labels for PDF ---
DESIGN_LABELS = {
    "yes": "Да, есть готовый",
    "no": "Нет, нужна разработка",
    "partial": "Частично готов",
}

OBJECT_TYPE_LABELS = {
    "store": "Магазин",
    "office": "Офис",
    "mall": "ТЦ",
    "restaurant": "Ресторан",
    "other": "Другое",
}

OUTDOOR_PRODUCT_LABELS = {
    "sign": "Вывеска",
    "decoration": "Оформление",
    "navigation": "Навигация",
    "other": "Другое",
}

INTERIOR_PRODUCT_LABELS = {
    "sign": "Вывеска",
    "decoration": "Оформление",
    "navigation": "Навигация",
    "stands": "Стенды",
    "other": "Другое",
}

PRINT_PRODUCT_LABELS = {
    "cards": "Визитки",
    "brochures": "Буклеты",
    "flyers": "Флаеры",
    "menus": "Меню",
    "other": "Другое",
}

SOUVENIR_PRODUCT_LABELS = {
    "tshirts": "Футболки",
    "caps": "Кепки",
    "pens": "Ручки",
    "bags": "Сумки",
    "other": "Другое",
}

MEASUREMENT_LABELS = {
    "yes": "Да",
    "no": "Нет",
}
