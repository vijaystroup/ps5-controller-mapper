"""
Constants, colors, key translation, and layout settings.
"""

# ── Window ─────────────────────────────────────────────────────────────────────
W, H = 1060, 720
TOPBAR_H = 52
DEADZONE = 0.08

# ── Colors ─────────────────────────────────────────────────────────────────────
BG       = (10, 12, 22)
PANEL    = (18, 20, 34)
CARD     = (28, 30, 46)
CARD_HI  = (38, 42, 62)
RIM      = (55, 58, 88)
RIM_HI   = (100, 105, 155)
WHITE    = (238, 240, 252)
GRAY     = (110, 115, 148)
DIM      = (55, 58, 85)
GREEN    = (40, 190, 90)
RED      = (210, 60, 60)
ACCENT   = (70, 140, 255)
ACCENT2  = (100, 170, 255)

BTN_COLS = [
    ((50, 120, 200), (80, 175, 255)),
    ((195, 60, 150), (255, 90, 200)),
    ((35, 165, 130), (60, 225, 175)),
    ((200, 155, 25), (255, 210, 60)),
    ((185, 48, 48), (255, 90, 90)),
    ((68, 68, 120), (140, 140, 220)),
    ((40, 140, 60), (70, 220, 110)),
    ((180, 100, 30), (255, 160, 60)),
]

# ── Layout ─────────────────────────────────────────────────────────────────────
BTN_R = 20
BTN_GRID_COLS = 5
BAR_H = 14
POPUP_W = 440
POPUP_H_BTN = 280
POPUP_H_AXIS = 440
MARGIN = 16
LEFT_W = 560

# ── Key translation (pygame key name → pyautogui/Quartz name) ─────────────────
KEY_XLAT = {
    "return": "enter", "escape": "esc", "left shift": "shiftleft",
    "right shift": "shiftright", "left ctrl": "ctrlleft", "right ctrl": "ctrlright",
    "left alt": "altleft", "right alt": "altright", "left meta": "command",
    "right meta": "command", "caps lock": "capslock", "page up": "pageup",
    "page down": "pagedown", "num lock": "numlock", "scroll lock": "scrolllock",
    "print screen": "printscreen",
}

def pg_to_pag(name: str) -> str:
    """Translate a pygame key name to a Quartz/pyautogui key name."""
    return KEY_XLAT.get(name, name)

def display_key(name: str) -> str:
    """Format a key name for display in the UI."""
    return name.upper() if len(name) == 1 else name.title()
