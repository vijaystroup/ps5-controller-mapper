"""
All pygame drawing functions for the controller mapper GUI.
"""
import pygame
import state
from config import (
    W, H, TOPBAR_H, MARGIN, LEFT_W,
    BG, PANEL, CARD, CARD_HI, RIM, RIM_HI,
    WHITE, GRAY, DIM, GREEN, RED, ACCENT, ACCENT2,
    BTN_COLS, BTN_R, BTN_GRID_COLS, BAR_H,
    POPUP_W, POPUP_H_BTN, POPUP_H_AXIS, DEADZONE,
)


# ── Fonts (call init_fonts() after pygame.init) ───────────────────────────────
F_XS = F_SM = F_MD = F_LG = F_XL = F_MONO = None


def init_fonts():
    """Initialize fonts — must be called after pygame.init()."""
    global F_XS, F_SM, F_MD, F_LG, F_XL, F_MONO

    def _make(size, bold=False):
        for n in ["SF Pro Display", "Helvetica Neue", "Arial"]:
            try:
                f = pygame.font.SysFont(n, size, bold=bold)
                if f:
                    return f
            except Exception:
                pass
        return pygame.font.SysFont(None, size, bold=bold)

    F_XS   = _make(11)
    F_SM   = _make(13)
    F_MD   = _make(14, True)
    F_LG   = _make(19, True)
    F_XL   = _make(24, True)
    F_MONO = pygame.font.SysFont("Menlo,Courier,monospace", 11)


# ── Drawing primitives ────────────────────────────────────────────────────────
def rr(surf, col, rect, rad=8, w=0):
    """Rounded rectangle."""
    pygame.draw.rect(surf, col, rect, w, border_radius=rad)


def lerp(c1, c2, t):
    """Linearly interpolate between two RGB colors."""
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def glow_circ(screen, col, pos, r, glow=12, alpha=90):
    """Draw a circle with a glow effect."""
    gr = r + glow
    s = pygame.Surface((gr * 2, gr * 2), pygame.SRCALPHA)
    for i in range(6, 0, -1):
        a = int(alpha * (i / 6) ** 2)
        pygame.draw.circle(s, (*col, a), (gr, gr), int(gr * (i / 6)))
    screen.blit(s, (pos[0] - gr, pos[1] - gr))
    pygame.draw.circle(screen, col, pos, r)


# ── Topbar ─────────────────────────────────────────────────────────────────────
def draw_topbar(screen, has_input: bool):
    pygame.draw.rect(screen, PANEL, (0, 0, W, TOPBAR_H))
    pygame.draw.line(screen, RIM, (0, TOPBAR_H), (W, TOPBAR_H), 1)

    # Controller name
    name = state.joystick.get_name() if state.joystick else "No controller"
    t = F_LG.render(f"🎮 {name}", True, WHITE if state.joystick else GRAY)
    screen.blit(t, (16, 8))
    sub = F_XS.render("Controller Mapper • ESC to quit", True, ACCENT)
    screen.blit(sub, (16, 32))

    # Mode toggle button
    tw, th = 150, 32
    tx = W - tw - 16
    ty = (TOPBAR_H - th) // 2
    state.toggle_rect = pygame.Rect(tx, ty, tw, th)
    is_active = state.mode == "active"
    bg = GREEN if is_active else (60, 60, 85)
    rr(screen, bg, state.toggle_rect, 16)
    rr(screen, (WHITE if is_active else RIM), state.toggle_rect, 16, w=2)
    label = "⚡ ACTIVE" if is_active else "✏️ EDIT MODE"
    col = WHITE if is_active else GRAY
    lt = F_MD.render(label, True, col)
    screen.blit(lt, (tx + tw // 2 - lt.get_width() // 2, ty + th // 2 - lt.get_height() // 2))

    # Warning if input helper not available
    if not has_input:
        warn = F_XS.render("⚠ Input helper not running", True, RED)
        screen.blit(warn, (tx - warn.get_width() - 10, ty + 8))

    # Last action feedback
    if state.last_action_timer > 0 and state.last_action:
        ac = F_MD.render(state.last_action, True, (100, 255, 130))
        screen.blit(ac, (tx - ac.get_width() - 20, ty + th // 2 - ac.get_height() // 2))


# ── Buttons panel ──────────────────────────────────────────────────────────────
def draw_buttons_panel(screen, x, y, w, n):
    cols = min(BTN_GRID_COLS, n) if n > 0 else 1
    rows_n = max(1, -(-n // cols)) if n > 0 else 1
    cell_w = (w - 24) // cols
    cell_h = BTN_R * 2 + 38
    total_h = 30 + rows_n * cell_h + 10

    rr(screen, CARD, (x, y, w, total_h), 10)
    rr(screen, RIM, (x, y, w, total_h), 10, w=1)

    cur_y = y + 8
    hdr = F_SM.render("BUTTONS", True, (70, 75, 118))
    screen.blit(hdr, (x + 12, cur_y))
    cur_y += 22

    for i in range(n):
        ci = i % cols
        ri = i // cols
        cx = x + 12 + ci * cell_w + cell_w // 2
        cy = cur_y + ri * cell_h + BTN_R + 4

        pressed = state.buttons.get(i, False)
        c_idle, c_act = BTN_COLS[i % len(BTN_COLS)]
        col = c_act if pressed else c_idle

        if pressed:
            glow_circ(screen, col, (cx, cy), BTN_R, glow=10, alpha=90)
        else:
            pygame.draw.circle(screen, col, (cx, cy), BTN_R)

        mapped = i in state.btn_map
        rim_c = ACCENT if mapped else (RIM_HI if pressed else RIM)
        pygame.draw.circle(screen, rim_c, (cx, cy), BTN_R, 2)
        lt = F_MD.render(str(i), True, WHITE)
        screen.blit(lt, (cx - lt.get_width() // 2, cy - lt.get_height() // 2))

        if mapped:
            m = state.btn_map[i]
            tag = f"Key: {m.get('display', m['value'])}" if m["type"] == "key" else f"Mouse: {m['value'].title()}"
            tt = F_XS.render(tag, True, ACCENT2)
            screen.blit(tt, (cx - tt.get_width() // 2, cy + BTN_R + 4))
        elif state.mode == "edit":
            tt = F_XS.render("click to map", True, DIM)
            screen.blit(tt, (cx - tt.get_width() // 2, cy + BTN_R + 4))

        cr = pygame.Rect(cx - cell_w // 2, cy - BTN_R - 4, cell_w, cell_h)
        state.main_rects.append((cr, ("button", i)))

    return y + total_h + 10


# ── Axes panel ─────────────────────────────────────────────────────────────────
def draw_axes_panel(screen, x, y, w, n):
    row_h = 52
    total_h = 30 + n * row_h + 10
    rr(screen, CARD, (x, y, w, total_h), 10)
    rr(screen, RIM, (x, y, w, total_h), 10, w=1)

    cur_y = y + 8
    hdr = F_SM.render("AXES", True, (70, 75, 118))
    screen.blit(hdr, (x + 12, cur_y))
    cur_y += 22

    bar_w = w - 180

    for i in range(n):
        ry = cur_y + i * row_h
        val = state.axes.get(i, 0.0)
        active = abs(val) > DEADZONE

        lt = F_SM.render(f"Axis {i}", True, WHITE if active else GRAY)
        screen.blit(lt, (x + 12, ry))

        vt = F_MONO.render(f"{val:+.3f}", True, ACCENT if active else GRAY)
        screen.blit(vt, (x + 60, ry))

        # Bar
        bx = x + 120
        by = ry + 2
        rr(screen, (28, 30, 48), (bx, by, bar_w, BAR_H), 5)
        mid = bx + bar_w // 2
        fw = max(int(abs(val) * (bar_w // 2)), 0)
        if fw:
            fx = mid if val >= 0 else mid - fw
            rr(screen, lerp((55, 90, 170), (80, 165, 255), min(abs(val), 1.0)), (fx, by, fw, BAR_H), 5)
        pygame.draw.line(screen, (75, 80, 118), (mid, by - 1), (mid, by + BAR_H + 1), 1)
        rr(screen, ACCENT if active else RIM, (bx, by, bar_w, BAR_H), 5, w=1)

        # Mapping tag
        mapped = i in state.axis_map
        tag_x = bx + bar_w + 8
        if mapped:
            m = state.axis_map[i]
            tp = m["type"]
            if tp == "key":
                disp = m.get("display", m.get("value", "?"))
                thresh = m.get("threshold", 0.5)
                tag = f"Key: {disp} T:{thresh:.1f}"
            else:
                tp_label = tp.replace("_", " ").title()
                sens = m.get("sensitivity", 8)
                inv = " ⇄" if m.get("invert") else ""
                tag = f"{tp_label} S:{sens}{inv}"
            tt = F_XS.render(tag, True, ACCENT2)
            screen.blit(tt, (tag_x, ry + 2))
        elif state.mode == "edit":
            tt = F_XS.render("click to map", True, DIM)
            screen.blit(tt, (tag_x, ry + 2))

        cr = pygame.Rect(x, ry - 2, w, row_h)
        state.main_rects.append((cr, ("axis", i)))

    return y + total_h + 10


# ── Hats panel ─────────────────────────────────────────────────────────────────
def draw_hats_panel(screen, x, y, w, n):
    if n == 0:
        return y
    arm = 22
    total_h = 30 + arm * 3 + 30
    rr(screen, CARD, (x, y, w, total_h), 10)
    rr(screen, RIM, (x, y, w, total_h), 10, w=1)

    hdr = F_SM.render("HATS / D-PAD", True, (70, 75, 118))
    screen.blit(hdr, (x + 12, y + 8))

    for h in range(n):
        hx_off = h * (arm * 3 + 20)
        cx = x + 12 + hx_off + arm * 3 // 2
        cy = y + 30 + arm + arm // 2
        hx, hy = state.hats.get(h, (0, 0))

        rr(screen, CARD_HI, (cx - arm // 2, cy - arm // 2, arm, arm), 4)
        arms = [
            (0, 1,  (cx - arm // 2, cy - arm - 3, arm, arm), "↑"),
            (0, -1, (cx - arm // 2, cy + 3, arm, arm),       "↓"),
            (-1, 0, (cx - arm - 3, cy - arm // 2, arm, arm), "←"),
            (1, 0,  (cx + 3, cy - arm // 2, arm, arm),       "→"),
        ]
        for dx, dy, rect, sym in arms:
            a = (hx == dx) if dx else (hy == dy)
            col = ACCENT if a else (50, 52, 74)
            rr(screen, col, rect, 4)
            rr(screen, RIM_HI if a else RIM, rect, 4, w=1)
            sl = F_SM.render(sym, True, WHITE if a else GRAY)
            screen.blit(sl, (rect[0] + rect[2] // 2 - sl.get_width() // 2,
                             rect[1] + rect[3] // 2 - sl.get_height() // 2))

        hl = F_XS.render(f"Hat {h} ({hx:+d},{hy:+d})", True, GRAY)
        screen.blit(hl, (cx - hl.get_width() // 2, cy + arm + 4))

    return y + total_h + 10


# ── Event log ──────────────────────────────────────────────────────────────────
def draw_log(screen, x, y, w, h_avail):
    if h_avail < 50:
        return
    rr(screen, CARD, (x, y, w, h_avail), 10)
    rr(screen, RIM, (x, y, w, h_avail), 10, w=1)
    hdr = F_XS.render("EVENT LOG", True, (70, 75, 118))
    screen.blit(hdr, (x + 10, y + 8))
    for i, e in enumerate(reversed(state.event_log)):
        fade = max(40, 200 - i * 20)
        t = F_MONO.render(e, True, (fade, fade + 8, fade + 28))
        screen.blit(t, (x + 10, y + 24 + i * 13))


# ── Background ─────────────────────────────────────────────────────────────────
def draw_bg(screen):
    screen.fill(BG)
    vig = pygame.Surface((W, H), pygame.SRCALPHA)
    for i in range(16):
        a = int(45 * (1 - i / 16))
        pygame.draw.rect(vig, (0, 0, 0, a), (i, i, W - i * 2, H - i * 2), 3)
    screen.blit(vig, (0, 0))

    if state.mode == "active":
        pygame.draw.rect(screen, (40, 190, 90, 60), (0, H - 4, W, 4))


# ── No controller screen ──────────────────────────────────────────────────────
def draw_no_ctrl(screen):
    t = F_XL.render("No Controller Detected", True, RED)
    s = F_MD.render("Plug in your controller — it will appear automatically.", True, GRAY)
    screen.blit(t, (W // 2 - t.get_width() // 2, H // 2 - 26))
    screen.blit(s, (W // 2 - s.get_width() // 2, H // 2 + 18))


# ── Popup helpers ──────────────────────────────────────────────────────────────
def draw_popup_overlay(screen):
    ov = pygame.Surface((W, H), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 150))
    screen.blit(ov, (0, 0))


def popup_btn(screen, x, y, w, h, label, col_bg, col_text=WHITE, col_rim=RIM):
    r = pygame.Rect(x, y, w, h)
    rr(screen, col_bg, r, 8)
    rr(screen, col_rim, r, 8, w=2)
    t = F_MD.render(label, True, col_text)
    screen.blit(t, (x + w // 2 - t.get_width() // 2, y + h // 2 - t.get_height() // 2))
    return r


# ── Button mapping popup ──────────────────────────────────────────────────────
def draw_button_popup(screen):
    state.popup_rects = []
    idx = state.popup["index"]
    ph = POPUP_H_BTN
    px = (W - POPUP_W) // 2
    py = (H - ph) // 2

    draw_popup_overlay(screen)
    rr(screen, (22, 24, 40), (px, py, POPUP_W, ph), 14)
    rr(screen, ACCENT, (px, py, POPUP_W, ph), 14, w=2)

    t = F_LG.render(f"Map Button #{idx}", True, WHITE)
    screen.blit(t, (px + 20, py + 16))

    cur = "None"
    if idx in state.btn_map:
        m = state.btn_map[idx]
        cur = f"Key: {m.get('display', m['value'])}" if m["type"] == "key" else f"Mouse: {m['value'].title()}"
    ct = F_SM.render(f"Current: {cur}", True, GRAY)
    screen.blit(ct, (px + 20, py + 48))

    if state.popup.get("state") == "listen_key":
        t = F_MD.render("Press any key on your keyboard...", True, ACCENT2)
        screen.blit(t, (px + POPUP_W // 2 - t.get_width() // 2, py + 120))
        r = popup_btn(screen, px + POPUP_W // 2 - 60, py + 180, 120, 36, "Cancel", (60, 40, 40), WHITE, RED)
        state.popup_rects.append((r, "cancel"))
        return

    oy = py + 80
    bw = POPUP_W - 40
    r = popup_btn(screen, px + 20, oy, bw, 36, "⌨  Press a key to bind...", (40, 50, 80), WHITE, ACCENT)
    state.popup_rects.append((r, "listen_key"))
    oy += 48

    mbw = (bw - 16) // 3
    for i, (ml, mv) in enumerate([("Mouse Left", "left"), ("Mouse Right", "right"), ("Mouse Middle", "middle")]):
        r = popup_btn(screen, px + 20 + i * (mbw + 8), oy, mbw, 36, ml, (50, 40, 60), WHITE, RIM_HI)
        state.popup_rects.append((r, f"mouse_{mv}"))
    oy += 52

    r = popup_btn(screen, px + 20, oy, (bw - 8) // 2, 36, "Clear", (60, 35, 35), WHITE, RED)
    state.popup_rects.append((r, "clear"))
    r = popup_btn(screen, px + 20 + (bw - 8) // 2 + 8, oy, (bw - 8) // 2, 36, "Cancel", (40, 40, 55), GRAY, RIM)
    state.popup_rects.append((r, "cancel"))


# ── Axis mapping popup ────────────────────────────────────────────────────────
def draw_axis_popup(screen):
    state.popup_rects = []
    idx = state.popup["index"]
    work = state.popup.get("working", {"type": None, "sensitivity": 8, "invert": False})
    ph = POPUP_H_AXIS
    px = (W - POPUP_W) // 2
    py = (H - ph) // 2

    draw_popup_overlay(screen)
    rr(screen, (22, 24, 40), (px, py, POPUP_W, ph), 14)
    rr(screen, ACCENT, (px, py, POPUP_W, ph), 14, w=2)

    val = state.axes.get(idx, 0.0)
    t = F_LG.render(f"Map Axis #{idx}", True, WHITE)
    screen.blit(t, (px + 20, py + 16))
    vt = F_SM.render(f"Live: {val:+.3f}", True, ACCENT2)
    screen.blit(vt, (px + POPUP_W - 20 - vt.get_width(), py + 20))

    cur_type = work.get("type")
    
    if cur_type == "key":
        disp = work.get("display", work.get("value", "None"))
        ct = F_SM.render(f"Type: Key -> {disp}", True, GRAY)
    else:
        ct = F_SM.render(f"Type: {cur_type or 'None'}", True, GRAY)
    screen.blit(ct, (px + 20, py + 48))

    # Listen for key state
    if state.popup.get("state") == "listen_key":
        t = F_MD.render("Press any key on your keyboard...", True, ACCENT2)
        screen.blit(t, (px + POPUP_W // 2 - t.get_width() // 2, py + 140))
        r = popup_btn(screen, px + POPUP_W // 2 - 60, py + 200, 120, 36, "Cancel", (60, 40, 40), WHITE, RED)
        state.popup_rects.append((r, "cancel"))
        return

    oy = py + 78
    bw = POPUP_W - 40
    hw = (bw - 8) // 2

    # Key binding button
    is_key = cur_type == "key"
    key_bg = ACCENT if is_key else (40, 50, 80)
    key_rim = WHITE if is_key else ACCENT
    r = popup_btn(screen, px + 20, oy, bw, 36, "    Bind a key (for triggers)...", key_bg, WHITE, key_rim)
    state.popup_rects.append((r, "listen_key"))
    oy += 44

    # Mouse/Scroll type buttons
    types = [("Mouse X", "mouse_x"), ("Mouse Y", "mouse_y"), ("Scroll Y", "scroll_y"), ("Scroll X", "scroll_x")]
    for i, (label, tp) in enumerate(types):
        col_i = i % 2
        row_i = i // 2
        bx = px + 20 + col_i * (hw + 8)
        by = oy + row_i * 44
        is_sel = cur_type == tp
        bg = ACCENT if is_sel else (40, 50, 80)
        rim = WHITE if is_sel else RIM
        r = popup_btn(screen, bx, by, hw, 36, label, bg, WHITE, rim)
        state.popup_rects.append((r, f"type_{tp}"))

    oy += 100

    # Speed slider (for mouse/scroll types)
    if cur_type and cur_type != "key":
        sens = work.get("sensitivity", 8)
        st = F_SM.render(f"Speed: {sens}", True, WHITE)
        screen.blit(st, (px + 20, oy + 6))
        r = popup_btn(screen, px + 180, oy, 40, 32, "-", (50, 40, 55), WHITE, RIM)
        state.popup_rects.append((r, "sens_down"))

        bar_x = px + 228
        bar_bw = 120
        rr(screen, (30, 32, 50), (bar_x, oy + 8, bar_bw, 16), 4)
        fill = min(sens / 30, 1.0)
        if fill > 0:
            rr(screen, ACCENT, (bar_x, oy + 8, int(bar_bw * fill), 16), 4)

        r = popup_btn(screen, px + 356, oy, 40, 32, "+", (50, 40, 55), WHITE, RIM)
        state.popup_rects.append((r, "sens_up"))
        oy += 44

    # Threshold slider (for key/trigger type)
    if cur_type == "key":
        thresh = work.get("threshold", 0.5)
        st = F_SM.render(f"Threshold: {thresh:.1f}", True, WHITE)
        screen.blit(st, (px + 20, oy + 6))
        r = popup_btn(screen, px + 180, oy, 40, 32, "-", (50, 40, 55), WHITE, RIM)
        state.popup_rects.append((r, "thresh_down"))
        
        bar_x = px + 228
        bar_bw = 120
        rr(screen, (30, 32, 50), (bar_x, oy + 8, bar_bw, 16), 4)
        fill = (thresh + 1.0) / 2.0
        r_width = int(bar_bw * fill)
        if r_width > 0:
            rr(screen, (200, 155, 25), (bar_x, oy + 8, r_width, 16), 4)
        
        val_fill = min(max((val + 1.0) / 2.0, 0.0), 1.0)
        marker_x = bar_x + int(val_fill * bar_bw)
        pygame.draw.line(screen, RED, (marker_x, oy + 4), (marker_x, oy + 28), 2)
        
        r = popup_btn(screen, px + 356, oy, 40, 32, "+", (50, 40, 55), WHITE, RIM)
        state.popup_rects.append((r, "thresh_up"))
        oy += 44

    # Invert toggle
    inv = work.get("invert", False)
    inv_bg = ACCENT if inv else (40, 40, 55)
    chk = "[ON] " if inv else "[OFF] "
    r = popup_btn(screen, px + 20, oy, bw, 32, f"{chk}Invert Axis", inv_bg, WHITE, RIM)
    state.popup_rects.append((r, "invert"))
    oy += 46

    # Done / Clear / Cancel
    r = popup_btn(screen, px + 20, oy, (bw - 16) // 3, 36, "Done", (30, 70, 50), WHITE, GREEN)
    state.popup_rects.append((r, "done"))
    r = popup_btn(screen, px + 20 + (bw - 16) // 3 + 8, oy, (bw - 16) // 3, 36, "Clear", (60, 35, 35), WHITE, RED)
    state.popup_rects.append((r, "clear"))
    r = popup_btn(screen, px + 20 + 2 * ((bw - 16) // 3 + 8), oy, (bw - 16) // 3, 36, "Cancel", (40, 40, 55), GRAY, RIM)
    state.popup_rects.append((r, "cancel"))

