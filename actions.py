"""
Input simulation via a Quartz subprocess.

SDL/pygame installs an HID-level event tap on macOS that intercepts
CGEvents posted from the same process.  To work around this, we spawn
a helper subprocess (input_helper.py) that has no SDL loaded and post
events from there via kCGSessionEventTap.
"""
import sys, os, json, subprocess
import state
from config import DEADZONE


# ── Subprocess management ──────────────────────────────────────────────────────
_helper = None
HAS_INPUT = False


def start_helper():
    """Launch the input_helper.py subprocess and wait for READY."""
    global _helper, HAS_INPUT
    if getattr(sys, 'frozen', False):
        cmd = [sys.executable, "--helper"]
    else:
        helper_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "input_helper.py")
        cmd = [sys.executable, helper_path]

    try:
        _helper = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            text=True, bufsize=1,
        )
        line = _helper.stdout.readline().strip()
        if line == "READY":
            HAS_INPUT = True
            print("✅ Input helper subprocess started")
        else:
            print(f"⚠️  Helper responded unexpectedly: {line}")
    except Exception as e:
        print(f"⚠️  Could not start input helper: {e}")


def stop_helper():
    """Shut down the helper subprocess gracefully."""
    global _helper
    if _helper and _helper.poll() is None:
        try:
            _send({"a": "quit"})
            _helper.wait(timeout=1)
        except Exception:
            _helper.kill()
        _helper = None


# ── Low-level IPC ──────────────────────────────────────────────────────────────
def _send(cmd: dict):
    """Send a JSON command to the helper subprocess via stdin."""
    if _helper and _helper.poll() is None:
        try:
            _helper.stdin.write(json.dumps(cmd) + "\n")
            _helper.stdin.flush()
        except Exception:
            pass


def _post_key(key_name: str, down: bool):
    _send({"a": "key", "k": key_name, "d": down})

def _post_mouse_btn(button: str, down: bool):
    _send({"a": "mb", "b": button, "d": down})

def _post_mouse_move(dx: int, dy: int):
    _send({"a": "mm", "x": dx, "y": dy})

def _post_scroll(dy: float, dx: float = 0):
    _send({"a": "sc", "y": dy, "x": dx})


# ── High-level action execution ───────────────────────────────────────────────
def exec_btn_down(idx: int):
    """Called on JOYBUTTONDOWN when mode == active."""
    if not HAS_INPUT:
        print(f"  [actions] input simulation not available")
        return
    if idx not in state.btn_map:
        return
    m = state.btn_map[idx]
    print(f"  [actions] btn {idx} DOWN → {m}")
    try:
        if m["type"] == "key":
            _post_key(m["value"], True)
            state.key_holds[idx] = m["value"]
            state.last_action = f"⌨  Key DOWN: {m['value']}"
            state.last_action_timer = 90
            state.event_log.append(f"→ KEY DOWN: {m['value']}")
        elif m["type"] == "mouse":
            _post_mouse_btn(m["value"], True)
            state.mouse_holds[idx] = m["value"]
            state.last_action = f"🖱  Mouse DOWN: {m['value']}"
            state.last_action_timer = 90
            state.event_log.append(f"→ MOUSE DOWN: {m['value']}")
    except Exception as e:
        print(f"    ✗ ERROR: {e}")
        state.event_log.append(f"ERR: {e}")


def exec_btn_up(idx: int):
    """Called on JOYBUTTONUP when mode == active."""
    if not HAS_INPUT:
        return
    try:
        if idx in state.key_holds:
            _post_key(state.key_holds.pop(idx), False)
        if idx in state.mouse_holds:
            _post_mouse_btn(state.mouse_holds.pop(idx), False)
    except Exception as e:
        state.event_log.append(f"ERR: {e}")


def exec_axes():
    """Called every frame when mode == active to process axis → mouse/scroll."""
    if not HAS_INPUT:
        return

    for idx, m in state.axis_map.items():
        if m.get("type") is None:
            continue
        val = state.axes.get(idx, 0.0)
        if abs(val) < DEADZONE:
            val = 0.0
        if m.get("invert"):
            val = -val
        sens = m.get("sensitivity", 8)

        if m["type"] == "key":
            threshold = m.get("threshold", 0.5)
            # Default check: if non-inverted, press when val >= threshold.
            # If inverted, 'val' was already inverted above (-val), so the check is still the same: val >= threshold
            is_pressed = val >= threshold
            was_pressed = idx in state.axis_key_holds
            if is_pressed and not was_pressed:
                _post_key(m["value"], True)
                state.axis_key_holds[idx] = m["value"]
                state.last_action = f"⌨  Trigger DOWN: {m['value']}"
                state.last_action_timer = 90
                state.event_log.append(f"→ AXIS {idx} KEY: {m['value']}")
                print(f"  [actions] axis {idx} trigger → key DOWN '{m['value']}'")
            elif not is_pressed and was_pressed:
                _post_key(state.axis_key_holds.pop(idx), False)
        elif m["type"] == "mouse_x":
            state.mouse_acc[0] += val * sens
        elif m["type"] == "mouse_y":
            state.mouse_acc[1] += val * sens
        elif m["type"] == "scroll_y":
            state.scroll_acc[0] += val * sens * 0.06
        elif m["type"] == "scroll_x":
            state.scroll_acc[1] += val * sens * 0.06

    try:
        dx, dy = int(state.mouse_acc[0]), int(state.mouse_acc[1])
        if dx or dy:
            _post_mouse_move(dx, dy)
            state.mouse_acc[0] -= dx
            state.mouse_acc[1] -= dy
        sy = int(state.scroll_acc[0])
        if sy:
            _post_scroll(-sy)
            state.scroll_acc[0] -= sy
        sx = int(state.scroll_acc[1])
        if sx:
            _post_scroll(0, sx)
            state.scroll_acc[1] -= sx
    except Exception as e:
        state.event_log.append(f"ERR: {e}")


def release_all():
    """Release all held keys and mouse buttons."""
    if not HAS_INPUT:
        return
    for k in list(state.key_holds.values()):
        try:
            _post_key(k, False)
        except Exception:
            pass
    for m in list(state.mouse_holds.values()):
        try:
            _post_mouse_btn(m, False)
        except Exception:
            pass
    for k in list(state.axis_key_holds.values()):
        try:
            _post_key(k, False)
        except Exception:
            pass
    state.key_holds.clear()
    state.mouse_holds.clear()
    state.axis_key_holds.clear()
    state.mouse_acc[0] = state.mouse_acc[1] = 0.0
    state.scroll_acc[0] = state.scroll_acc[1] = 0.0
