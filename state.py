"""
Shared mutable state for the controller mapper.
All modules import this to read/write shared data.
"""
import collections
import pygame

# ── Controller state ───────────────────────────────────────────────────────────
buttons: dict[int, bool] = {}
axes: dict[int, float] = {}
hats: dict[int, tuple] = {}
joystick = None

# ── Mapping data ───────────────────────────────────────────────────────────────
btn_map: dict[int, dict] = {}   # idx → {"type":"key"|"mouse", "value":"a"|"left", "display":"A"}
axis_map: dict[int, dict] = {}  # idx → {"type":"mouse_x"|..., "sensitivity":8, "invert":False}

# ── UI state ───────────────────────────────────────────────────────────────────
mode = "edit"          # "edit" or "active"
popup = None           # None or dict with popup state
popup_rects: list = [] # [(rect, action_id), ...]
main_rects: list = []  # [(rect, ("button"|"axis", idx)), ...]
toggle_rect = pygame.Rect(0, 0, 0, 0)

# ── Active mode execution state ────────────────────────────────────────────────
key_holds: dict[int, str] = {}
mouse_holds: dict[int, str] = {}
axis_key_holds: dict[int, str] = {}
mouse_acc = [0.0, 0.0]
scroll_acc = [0.0, 0.0]
last_action = ""
last_action_timer = 0

# ── Logging ────────────────────────────────────────────────────────────────────
event_log = collections.deque(maxlen=8)
