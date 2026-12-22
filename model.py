from datetime import date
from calendar import Calendar

NAME = "WinPhotoCalendar"
DATA_FOLDER = "Themed Photo Calendar"  # Shared preferences and single-instance lock since v0.1
VERSION = "0.3.2"
MONTHS = "Gennaio Febbraio Marzo Aprile Maggio Giugno Luglio Agosto Settembre Ottobre Novembre Dicembre".split()


def shift(day, delta):
    year, month = divmod(day.year * 12 + day.month - 1 + delta, 12)
    return date(year, month + 1, 1) if 1 <= year <= 9999 else day


def weeks(day):
    return Calendar().monthdayscalendar(day.year, day.month)


def clamp(value, start, extent, size):
    return max(start, min(value, start + extent - size))


def placement(area, bubble, panel):
    x, y, w, h = area
    bx, by, size = bubble
    pw, ph = panel
    left, right = bx - x, x + w - bx - size
    up, down = by - y, y + h - by - size
    px = bx - pw - 10 if left > right else bx + size + 10
    py = by if down >= up else by + size - ph
    if max(left, right) < pw + 10 and max(up, down) >= ph + 10:
        px = bx + (size - pw) // 2
        py = by - ph - 10 if up > down else by + size + 10
    return clamp(px, x, w, pw), clamp(py, y, h, ph)
