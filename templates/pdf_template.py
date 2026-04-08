"""PDF styling constants for ReportLab."""

from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm

# Page
PAGE_MARGIN = 20 * mm

# Colors
COLOR_PRIMARY = HexColor("#1a237e")  # Dark blue
COLOR_SECONDARY = HexColor("#37474f")  # Dark gray
COLOR_LIGHT_BG = HexColor("#f5f5f5")  # Light gray background
COLOR_BORDER = HexColor("#e0e0e0")

# Font sizes
FONT_TITLE = 18
FONT_SECTION = 13
FONT_BODY = 10
FONT_SMALL = 8

# Spacing
SECTION_SPACING = 8 * mm
LINE_SPACING = 4 * mm
