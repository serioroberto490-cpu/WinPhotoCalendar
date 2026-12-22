"""Windows desktop placement without modifying Explorer."""
import ctypes as c
from ctypes import wintypes as w

user = c.WinDLL("user32", use_last_error=True)


def api(name, result, *args):
    func = getattr(user, name)
    func.argtypes = args
    func.restype = result
    return func


top = api("GetTopWindow", w.HWND, w.HWND)
next_window = api("GetWindow", w.HWND, w.HWND, w.UINT)
visible = api("IsWindowVisible", w.BOOL, w.HWND)
minimized = api("IsIconic", w.BOOL, w.HWND)
get_class = api("GetClassNameW", c.c_int, w.HWND, w.LPWSTR, c.c_int)
position = api("SetWindowPos", w.BOOL, w.HWND, w.HWND, c.c_int, c.c_int,
               c.c_int, c.c_int, w.UINT)
key = api("GetAsyncKeyState", c.c_short, c.c_int)
window_at = api("WindowFromPoint", w.HWND, w.POINT)
cursor = api("GetCursorPos", w.BOOL, c.POINTER(w.POINT))


def set_topmost(hwnd, enabled):
    return position(hwnd, -1 if enabled else -2, 0, 0, 0, 0, 0x13)


def lower_to_desktop(hwnd, siblings):
    # Keep Explorer's desktop below us. HWND_BOTTOM alone can hide the widget.
    current = top(None)
    seen = set()
    last = None
    name = c.create_unicode_buffer(256)
    while current and current not in seen:
        seen.add(current)
        if current not in siblings and visible(current) and not minimized(current):
            get_class(current, name, len(name))
            if name.value in ("Progman", "WorkerW"):
                break
            last = current
        current = next_window(current, 2)  # GW_HWNDNEXT
    if last:
        position(hwnd, last, 0, 0, 0, 0, 0x13)  # no move, resize or activation


def pointer_window():
    point = w.POINT()
    cursor(c.byref(point))
    return window_at(point)


def no_activate(message):
    return w.MSG.from_address(int(message)).message == 0x21  # WM_MOUSEACTIVATE
