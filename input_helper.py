"""
Input helper subprocess — posts Quartz CGEvents without SDL interference.
Reads JSON commands from stdin, one per line.
"""
import sys, json
import Quartz

MAC_KEYCODES = {
    'a': 0x00, 's': 0x01, 'd': 0x02, 'f': 0x03, 'h': 0x04, 'g': 0x05,
    'z': 0x06, 'x': 0x07, 'c': 0x08, 'v': 0x09, 'b': 0x0B, 'q': 0x0C,
    'w': 0x0D, 'e': 0x0E, 'r': 0x0F, 'y': 0x10, 't': 0x11, '1': 0x12,
    '2': 0x13, '3': 0x14, '4': 0x15, '6': 0x16, '5': 0x17, '=': 0x18,
    '9': 0x19, '7': 0x1A, '-': 0x1B, '8': 0x1C, '0': 0x1D, ']': 0x1E,
    'o': 0x1F, 'u': 0x20, '[': 0x21, 'i': 0x22, 'p': 0x23, 'l': 0x25,
    'j': 0x26, "'": 0x27, 'k': 0x28, ';': 0x29, '\\': 0x2A, ',': 0x2B,
    '/': 0x2C, 'n': 0x2D, 'm': 0x2E, '.': 0x2F, '`': 0x32,
    'space': 0x31, 'enter': 0x24, 'return': 0x24, 'tab': 0x30,
    'backspace': 0x33, 'delete': 0x33, 'esc': 0x35, 'escape': 0x35,
    'command': 0x37, 'shift': 0x38, 'shiftleft': 0x38, 'capslock': 0x39,
    'option': 0x3A, 'altleft': 0x3A, 'control': 0x3B, 'ctrlleft': 0x3B,
    'shiftright': 0x3C, 'altright': 0x3D, 'ctrlright': 0x3E,
    'up': 0x7E, 'down': 0x7D, 'left': 0x7B, 'right': 0x7C,
    'f1': 0x7A, 'f2': 0x78, 'f3': 0x63, 'f4': 0x76, 'f5': 0x60,
    'f6': 0x61, 'f7': 0x62, 'f8': 0x64, 'f9': 0x65, 'f10': 0x6D,
    'f11': 0x67, 'f12': 0x6F,
    'home': 0x73, 'end': 0x77, 'pageup': 0x74, 'pagedown': 0x79,
}

TAP = Quartz.kCGSessionEventTap

def do_key(key_name, down):
    kc = MAC_KEYCODES.get(key_name.lower(), -1)
    if kc < 0:
        return
    ev = Quartz.CGEventCreateKeyboardEvent(None, kc, down)
    if len(key_name) == 1:
        Quartz.CGEventKeyboardSetUnicodeString(ev, 1, key_name)
    Quartz.CGEventPost(TAP, ev)

def do_mouse_btn(button, down):
    pos = Quartz.CGEventGetLocation(Quartz.CGEventCreate(None))
    if button == 'left':
        et = Quartz.kCGEventLeftMouseDown if down else Quartz.kCGEventLeftMouseUp
        bt = Quartz.kCGMouseButtonLeft
    elif button == 'right':
        et = Quartz.kCGEventRightMouseDown if down else Quartz.kCGEventRightMouseUp
        bt = Quartz.kCGMouseButtonRight
    else:
        et = Quartz.kCGEventOtherMouseDown if down else Quartz.kCGEventOtherMouseUp
        bt = Quartz.kCGMouseButtonCenter
    ev = Quartz.CGEventCreateMouseEvent(None, et, pos, bt)
    Quartz.CGEventPost(TAP, ev)

def do_mouse_move(dx, dy):
    pos = Quartz.CGEventGetLocation(Quartz.CGEventCreate(None))
    new = (pos.x + dx, pos.y + dy)
    ev = Quartz.CGEventCreateMouseEvent(None, Quartz.kCGEventMouseMoved, new, 0)
    Quartz.CGEventPost(TAP, ev)

def do_scroll(dy, dx=0):
    ev = Quartz.CGEventCreateScrollWheelEvent(
        None, Quartz.kCGScrollEventUnitLine, 2, int(dy), int(dx))
    Quartz.CGEventPost(TAP, ev)

# Signal ready
print("READY", flush=True)

# Read commands from stdin
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    try:
        cmd = json.loads(line)
        a = cmd.get("a")
        if a == "key":
            do_key(cmd["k"], cmd["d"])
        elif a == "mb":
            do_mouse_btn(cmd["b"], cmd["d"])
        elif a == "mm":
            do_mouse_move(cmd["x"], cmd["y"])
        elif a == "sc":
            do_scroll(cmd.get("y", 0), cmd.get("x", 0))
        elif a == "quit":
            break
    except Exception as e:
        print(f"ERR: {e}", file=sys.stderr, flush=True)
