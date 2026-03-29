"""
Universal Controller Mapper — Entry Point
Detects any gamepad, shows a live GUI, and maps controller inputs
to keyboard / mouse actions via a Quartz helper subprocess.
"""
import sys, os

if "--helper" in sys.argv:
    import input_helper
    sys.exit(0)

import pygame

# ── SDL hint must be set BEFORE pygame.init() ──────────────────────────────────
os.environ["SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS"] = "1"

# ── Project imports ────────────────────────────────────────────────────────────
import state
from config import W, H, TOPBAR_H, MARGIN, LEFT_W, POPUP_W, POPUP_H_BTN, POPUP_H_AXIS, pg_to_pag, display_key
from mappings import save_maps, load_maps
import actions
import ui

# ── Pygame init ────────────────────────────────────────────────────────────────
pygame.init()
pygame.joystick.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Controller Mapper")
clock = pygame.time.Clock()
ui.init_fonts()

# ── Start input helper subprocess ──────────────────────────────────────────────
actions.start_helper()


# ── Controller init ────────────────────────────────────────────────────────────
def init_joystick():
    """Detect and initialize the first connected controller."""
    if pygame.joystick.get_count() > 0:
        state.joystick = pygame.joystick.Joystick(0)
        state.joystick.init()
        state.buttons.clear()
        state.axes.clear()
        state.hats.clear()
        for i in range(state.joystick.get_numbuttons()):
            state.buttons[i] = False
        for i in range(state.joystick.get_numaxes()):
            state.axes[i] = 0.0
        for i in range(state.joystick.get_numhats()):
            state.hats[i] = (0, 0)
        print(f"Controller: {state.joystick.get_name()}")
        print(f"  Buttons: {state.joystick.get_numbuttons()}  "
              f"Axes: {state.joystick.get_numaxes()}  "
              f"Hats: {state.joystick.get_numhats()}")


init_joystick()
load_maps()


# ── Popup action handler ──────────────────────────────────────────────────────
def handle_popup_action(action: str):
    """Respond to a click on a popup button."""
    if state.popup is None:
        return

    if state.popup["type"] == "button":
        idx = state.popup["index"]
        if action == "listen_key":
            state.popup["state"] = "listen_key"
        elif action.startswith("mouse_"):
            mv = action.split("_", 1)[1]
            state.btn_map[idx] = {"type": "mouse", "value": mv}
            save_maps()
            state.popup = None
        elif action == "clear":
            state.btn_map.pop(idx, None)
            save_maps()
            state.popup = None
        elif action == "cancel":
            state.popup = None

    elif state.popup["type"] == "axis":
        work = state.popup.get("working", {"type": None, "sensitivity": 8, "invert": False})
        idx = state.popup["index"]
        if action.startswith("type_"):
            tp = action.split("_", 1)[1]
            work["type"] = tp
            state.popup["working"] = work
            state.axis_map[idx] = work.copy()
            save_maps()
        elif action == "sens_down":
            work["sensitivity"] = max(1, work.get("sensitivity", 8) - 1)
            state.popup["working"] = work
            if idx in state.axis_map:
                state.axis_map[idx] = work.copy()
                save_maps()
        elif action == "sens_up":
            work["sensitivity"] = min(30, work.get("sensitivity", 8) + 1)
            state.popup["working"] = work
            if idx in state.axis_map:
                state.axis_map[idx] = work.copy()
                save_maps()
        elif action == "thresh_down":
            work["threshold"] = max(-0.9, work.get("threshold", 0.5) - 0.1)
            state.popup["working"] = work
            if idx in state.axis_map:
                state.axis_map[idx] = work.copy()
                save_maps()
        elif action == "thresh_up":
            work["threshold"] = min(0.9, work.get("threshold", 0.5) + 0.1)
            state.popup["working"] = work
            if idx in state.axis_map:
                state.axis_map[idx] = work.copy()
                save_maps()
        elif action == "listen_key":
            state.popup["state"] = "listen_key"
        elif action == "invert":
            work["invert"] = not work.get("invert", False)
            state.popup["working"] = work
            if idx in state.axis_map:
                state.axis_map[idx] = work.copy()
                save_maps()
        elif action == "done":
            state.popup = None
        elif action == "clear":
            state.axis_map.pop(idx, None)
            save_maps()
            state.popup = None
        elif action == "cancel":
            state.popup = None


# ── Main loop ──────────────────────────────────────────────────────────────────
running = True
while running:
    clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Key listen mode for button/axis popup
        if state.popup and state.popup.get("state") == "listen_key":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    state.popup["state"] = "choose"
                else:
                    kn = pygame.key.name(event.key)
                    pag = pg_to_pag(kn)
                    if state.popup["type"] == "button":
                        state.btn_map[state.popup["index"]] = {
                            "type": "key", "value": pag, "display": display_key(kn),
                        }
                        save_maps()
                        state.popup = None
                    elif state.popup["type"] == "axis":
                        work = state.popup["working"]
                        work["type"] = "key"
                        work["value"] = pag
                        work["display"] = display_key(kn)
                        work.setdefault("threshold", 0.5)
                        state.axis_map[state.popup["index"]] = work.copy()
                        save_maps()
                        state.popup = None
                continue

        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE and not state.popup:
            running = False

        # ── Controller events ──────────────────────────────────────────────
        if event.type == pygame.JOYBUTTONDOWN:
            state.buttons[event.button] = True
            state.event_log.append(f"BTN DOWN #{event.button}")
            print(f"BTN #{event.button} DOWN (mode={state.mode})")
            if state.mode == "active":
                actions.exec_btn_down(event.button)

        if event.type == pygame.JOYBUTTONUP:
            state.buttons[event.button] = False
            state.event_log.append(f"BTN UP   #{event.button}")
            if state.mode == "active":
                actions.exec_btn_up(event.button)

        if event.type == pygame.JOYAXISMOTION:
            state.axes[event.axis] = event.value

        if event.type == pygame.JOYHATMOTION:
            state.hats[event.hat] = event.value

        if event.type == pygame.JOYDEVICEADDED:
            init_joystick()
        if event.type == pygame.JOYDEVICEREMOVED:
            state.joystick = None
            state.buttons.clear()
            state.axes.clear()
            state.hats.clear()
            actions.release_all()

        # ── Mouse clicks ───────────────────────────────────────────────────
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = event.pos

            # Mode toggle
            if state.toggle_rect.collidepoint(pos):
                if state.mode == "edit":
                    state.mode = "active"
                    print(f"\n{'=' * 50}")
                    print(f"MODE → ACTIVE")
                    print(f"Button mappings: {state.btn_map}")
                    print(f"Axis mappings:   {state.axis_map}")
                    print(f"{'=' * 50}")
                    print(f"Click on another app and press controller buttons.\n")
                else:
                    state.mode = "edit"
                    actions.release_all()
                    print(f"\nMODE → EDIT\n")
                continue

            # Popup clicks
            if state.popup:
                handled = False
                for r, aid in state.popup_rects:
                    if r.collidepoint(pos):
                        handle_popup_action(aid)
                        handled = True
                        break
                if not handled:
                    ppx = (W - POPUP_W) // 2
                    pph = POPUP_H_BTN if state.popup["type"] == "button" else POPUP_H_AXIS
                    ppy = (H - pph) // 2
                    card = pygame.Rect(ppx, ppy, POPUP_W, pph)
                    if not card.collidepoint(pos):
                        state.popup = None

            # Main panel clicks (edit mode only)
            elif state.mode == "edit":
                for r, (itype, idx) in state.main_rects:
                    if r.collidepoint(pos):
                        if itype == "button":
                            state.popup = {"type": "button", "index": idx, "state": "choose"}
                        elif itype == "axis":
                            existing = state.axis_map.get(idx, {"type": None, "sensitivity": 8, "invert": False})
                            state.popup = {"type": "axis", "index": idx, "working": existing.copy()}
                        break

    # Execute axis actions when active
    if state.mode == "active":
        actions.exec_axes()

    # Tick down the action feedback timer
    if state.last_action_timer > 0:
        state.last_action_timer -= 1

    # ── Draw ───────────────────────────────────────────────────────────────
    state.main_rects = []
    state.popup_rects = []
    ui.draw_bg(screen)
    ui.draw_topbar(screen, actions.HAS_INPUT)

    if state.joystick is None:
        ui.draw_no_ctrl(screen)
    else:
        nb = state.joystick.get_numbuttons()
        na = state.joystick.get_numaxes()
        nh = state.joystick.get_numhats()

        RIGHT_W = W - LEFT_W - MARGIN * 3
        top = TOPBAR_H + 10

        left_y = ui.draw_buttons_panel(screen, MARGIN, top, LEFT_W, nb)
        if nh > 0:
            left_y = ui.draw_hats_panel(screen, MARGIN, left_y, LEFT_W, nh)

        rx = MARGIN * 2 + LEFT_W
        right_y = ui.draw_axes_panel(screen, rx, top, RIGHT_W, na)

        log_h = H - right_y - MARGIN
        if log_h > 50:
            ui.draw_log(screen, rx, right_y, RIGHT_W, log_h)

    # Draw popup on top
    if state.popup:
        if state.popup["type"] == "button":
            ui.draw_button_popup(screen)
        elif state.popup["type"] == "axis":
            ui.draw_axis_popup(screen)

    pygame.display.flip()

# ── Cleanup ────────────────────────────────────────────────────────────────────
actions.release_all()
actions.stop_helper()
pygame.quit()
sys.exit()
