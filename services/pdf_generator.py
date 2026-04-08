"""PDF report generation with Cyrillic (Russian) support using ReportLab."""

from __future__ import annotations

import io
import os
from datetime import datetime

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from bot.messages import (
    DESIGN_LABELS,
    INTERIOR_PRODUCT_LABELS,
    MEASUREMENT_LABELS,
    OBJECT_TYPE_LABELS,
    OUTDOOR_PRODUCT_LABELS,
    PRINT_PRODUCT_LABELS,
    SOUVENIR_PRODUCT_LABELS,
)
from models.client_request import Category, CATEGORY_NAMES, Session
from templates.pdf_template import (
    COLOR_BORDER,
    COLOR_LIGHT_BG,
    COLOR_PRIMARY,
    COLOR_SECONDARY,
    FONT_BODY,
    FONT_SECTION,
    FONT_SMALL,
    FONT_TITLE,
    LINE_SPACING,
    PAGE_MARGIN,
    SECTION_SPACING,
)

# Register Cyrillic font
_FONT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "fonts")
_FONT_REGISTERED = False


def _register_fonts() -> None:
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return

    regular = os.path.join(_FONT_DIR, "DejaVuSans.ttf")
    bold = os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf")

    if os.path.exists(regular):
        pdfmetrics.registerFont(TTFont("DejaVu", regular))
    if os.path.exists(bold):
        pdfmetrics.registerFont(TTFont("DejaVu-Bold", bold))

    _FONT_REGISTERED = True


def _get_styles() -> dict[str, ParagraphStyle]:
    _register_fonts()
    font = "DejaVu" if os.path.exists(os.path.join(_FONT_DIR, "DejaVuSans.ttf")) else "Helvetica"
    font_bold = "DejaVu-Bold" if os.path.exists(os.path.join(_FONT_DIR, "DejaVuSans-Bold.ttf")) else "Helvetica-Bold"

    return {
        "title": ParagraphStyle(
            "title", fontName=font_bold, fontSize=FONT_TITLE,
            textColor=COLOR_PRIMARY, spaceAfter=6 * mm,
        ),
        "section": ParagraphStyle(
            "section", fontName=font_bold, fontSize=FONT_SECTION,
            textColor=COLOR_PRIMARY, spaceBefore=4 * mm, spaceAfter=2 * mm,
        ),
        "body": ParagraphStyle(
            "body", fontName=font, fontSize=FONT_BODY,
            textColor=COLOR_SECONDARY, leading=14,
        ),
        "small": ParagraphStyle(
            "small", fontName=font, fontSize=FONT_SMALL,
            textColor=COLOR_SECONDARY,
        ),
    }


def _label(value: str | None, labels: dict[str, str]) -> str:
    """Convert an option ID to a human-readable label."""
    if not value:
        return "—"
    return labels.get(value, value)


def _make_table(rows: list[tuple[str, str]], styles: dict) -> Table:
    """Create a two-column label-value table."""
    table_data = []
    for label, value in rows:
        table_data.append([
            Paragraph(f"<b>{label}</b>", styles["body"]),
            Paragraph(value or "—", styles["body"]),
        ])

    table = Table(table_data, colWidths=[55 * mm, 110 * mm])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, COLOR_BORDER),
        ("BACKGROUND", (0, 0), (0, -1), COLOR_LIGHT_BG),
    ]))
    return table


def generate_pdf(session: Session) -> bytes:
    """Generate a PDF report from completed session data. Returns PDF bytes."""
    styles = _get_styles()
    data = session.data
    category = session.category

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        leftMargin=PAGE_MARGIN, rightMargin=PAGE_MARGIN,
        topMargin=PAGE_MARGIN, bottomMargin=PAGE_MARGIN,
    )

    elements = []

    # Title
    elements.append(Paragraph("Заявка на рекламные услуги", styles["title"]))
    now = datetime.utcnow().strftime("%d.%m.%Y %H:%M")
    elements.append(Paragraph(f"Дата: {now} (UTC)", styles["small"]))
    elements.append(Spacer(1, SECTION_SPACING))

    # Category
    cat_name = CATEGORY_NAMES.get(category, "—") if category else "—"
    elements.append(Paragraph("Категория", styles["section"]))
    elements.append(Paragraph(cat_name, styles["body"]))
    elements.append(Spacer(1, LINE_SPACING))

    # Base info
    elements.append(Paragraph("Общие данные", styles["section"]))
    base_rows = [
        ("Сроки", data.get("deadline", "—")),
        ("Дизайн", _label(data.get("design"), DESIGN_LABELS)),
    ]
    elements.append(_make_table(base_rows, styles))
    elements.append(Spacer(1, SECTION_SPACING))

    # Category-specific details
    elements.append(Paragraph("Детали заказа", styles["section"]))
    detail_rows = _get_category_rows(category, data)
    if detail_rows:
        elements.append(_make_table(detail_rows, styles))
    else:
        elements.append(Paragraph("—", styles["body"]))
    elements.append(Spacer(1, SECTION_SPACING))

    # Contact info
    elements.append(Paragraph("Контактная информация", styles["section"]))
    contact_rows = [
        ("Имя", data.get("name", "—")),
        ("Телефон", data.get("phone_contact", "—")),
        ("Компания", data.get("company", "—") or "—"),
    ]
    elements.append(_make_table(contact_rows, styles))

    doc.build(elements)
    return buffer.getvalue()


def _get_category_rows(category: Category | None, data: dict) -> list[tuple[str, str]]:
    """Get category-specific rows for the PDF table."""
    if category == Category.OUTDOOR:
        return [
            ("Адрес", data.get("address", "—")),
            ("Тип объекта", _label(data.get("object_type"), OBJECT_TYPE_LABELS)),
            ("Продукт", _label(data.get("product"), OUTDOOR_PRODUCT_LABELS)),
            ("Выезд на замер", _label(data.get("measurement"), MEASUREMENT_LABELS)),
            ("Примечания", data.get("notes", "—") or "—"),
        ]
    elif category == Category.INTERIOR:
        return [
            ("Адрес", data.get("address", "—")),
            ("Тип объекта", _label(data.get("object_type"), OBJECT_TYPE_LABELS)),
            ("Продукт", _label(data.get("product"), INTERIOR_PRODUCT_LABELS)),
            ("Выезд на замер", _label(data.get("measurement"), MEASUREMENT_LABELS)),
            ("Примечания", data.get("notes", "—") or "—"),
        ]
    elif category == Category.PRINT:
        return [
            ("Продукт", _label(data.get("product"), PRINT_PRODUCT_LABELS)),
            ("Тираж", data.get("quantity", "—")),
            ("Примечания", data.get("notes", "—") or "—"),
        ]
    elif category == Category.SOUVENIR:
        return [
            ("Продукт", _label(data.get("product"), SOUVENIR_PRODUCT_LABELS)),
            ("Количество", data.get("quantity", "—")),
            ("Брендирование", data.get("notes", "—") or "—"),
        ]
    return []
