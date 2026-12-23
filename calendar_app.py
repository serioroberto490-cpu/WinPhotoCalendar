import sys
from datetime import date, datetime
from pathlib import Path
from sqlite3 import Error

from PySide6.QtCore import Qt, QPoint, QRect, QSettings, QTimer, QStandardPaths, QLockFile
from PySide6.QtGui import (QColor, QFont, QIcon, QLinearGradient, QPainter,
                           QPainterPath, QPen, QPixmap, QPolygon)
from PySide6.QtWidgets import QApplication, QWidget, QMenu, QSystemTrayIcon, QPushButton

import desktop
from agenda import Agenda
from agenda_dialog import AgendaDialog, date_label
from photos import PhotoSettings, BubbleSettings, photo_path, migrate, load_image, crop
from rotation import Rotation
from model import NAME, DATA_FOLDER, VERSION, MONTHS, clamp, placement, shift, weeks


def gradient(height, colors):
    brush = QLinearGradient(0, 0, 0, height)
    for i, color in enumerate(colors):
        brush.setColorAt(i / (len(colors) - 1), QColor(color))
    return brush


def text(p, rect, value, size, color="white", bold=False):
    font = QFont("Segoe UI")
    font.setPixelSize(size)
    font.setWeight(QFont.DemiBold if bold else QFont.Normal)
    p.setFont(font)
    p.setPen(QColor(color))
    p.drawText(rect, Qt.AlignCenter, value)


def landscape(p, month):
    """Illustrated placeholder for the future monthly photo."""
    p.save()
    p.translate(10, 10)
    clip = QPainterPath()
    clip.addRoundedRect(0, 0, 340, 172, 14, 14)
    p.setClipPath(clip)
    sky = (("#44649a", "#f0acac", "#ffe4bb"),
           ("#508cad", "#addfdc", "#ffe2b3"),
           ("#7968af", "#fd9083", "#ffd897"),
           ("#556391", "#dc8182", "#ffbe80"))[(month % 12) // 3]
    p.fillRect(0, 0, 340, 119, gradient(119, sky))
    p.setPen(Qt.NoPen)
    p.setBrush(QColor("#fff4d0"))
    p.drawEllipse(220, 32, 46, 46)
    for color, ridge in [
        ("#917996", [(0, 60), (38, 74), (84, 36), (117, 70), (134, 61),
                     (193, 104), (249, 78), (270, 83), (306, 56), (340, 67)]),
        ("#515d82", [(0, 69), (44, 91), (78, 70), (132, 98), (160, 92),
                     (207, 113), (250, 97), (289, 94), (340, 71)])]:
        p.setBrush(QColor(color))
        p.drawPolygon(QPolygon([QPoint(*v) for v in ridge + [(340, 119), (0, 119)]]))
    p.translate(0, 117)
    p.fillRect(0, 0, 340, 55, gradient(55, (sky[2], "#7394ae", "#314765")))
    for i in range(12):
        p.fillRect(228 - i % 4 * 6, i * 4, 8 + (i * 13) % 35, 1, QColor("#bbfff6d8"))
    p.setBrush(QColor("#192f49"))
    for x in range(0, 345, 5):
        base = 54 - max(0, 155 - x, x - 270) // 4
        h = (54 - base) * (3 + x % 7) // 5
        p.fillRect(x, base, 6, 56 - base, QColor("#192f49"))
        p.drawPolygon(QPolygon([QPoint(x - 6, base + 2), QPoint(x + 2, base - h),
                                QPoint(x + 10, base + 2)]))
    p.restore()


class Surface(QWidget):
    def __init__(self):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowDoesNotAcceptFocus)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setWindowTitle(NAME)

    def nativeEvent(self, kind, message):
        if desktop.no_activate(message):
            return True, 3  # MA_NOACTIVATE: deliver clicks without raising
        return super().nativeEvent(kind, message)


class Panel(Surface):
    def __init__(self, bubble):
        super().__init__()
        self.bubble = bubble
        self.month = bubble.today.replace(day=1)
        self.markers = set()
        self.selected_day = None
        self.agenda_dialog = None
        self.rotation = Rotation(bubble.settings, self.reload_photo)
        self.reload_photo()
        self.setFixedSize(360, 460)
        self.setStyleSheet("""
            QPushButton { border:none; border-radius:10px; background:#344b62;
                          color:#eef7ff; font: 13px 'Segoe UI'; }
            QPushButton:hover { background:#496884; }
            QPushButton:checked { background:#9be2db; color:#152e43; }
            QPushButton:pressed { background:#6594aa; }
        """)
        self.button("‹", 13, 190, 36, lambda: self.navigate(-1), "Mese precedente")
        self.button("›", 311, 190, 36, lambda: self.navigate(1), "Mese successivo")
        self.lock = self.button("Blocca", 14, 413, 76, bubble.toggle_lock, "Blocca la posizione")
        self.lock.setCheckable(True)
        self.lock.setChecked(bubble.locked)
        self.button("Oggi", 99, 413, 76, self.reset, "Torna al mese corrente")
        self.notes_button = self.button("Note", 184, 413, 76, self.open_agenda, "Apri tutte le note")
        self.pin = self.button("Fissa", 269, 413, 77, self.watch, "Mantieni aperto il calendario")
        self.pin.setCheckable(True)
        self.outside = QTimer(self, interval=32)
        self.outside.timeout.connect(self.check_outside)
        self.month_button = self.button("", 57, 190, 149, self.show_months, "Scegli mese")
        self.year_button = self.button("", 212, 190, 91, self.show_years, "Scegli anno")
        for b in (self.month_button, self.year_button):
            b.setStyleSheet("QPushButton {background:transparent; font:600 18px 'Segoe UI';}"
                            "QPushButton:hover {background:#496884;}")
        self.choices = []
        for i in range(12):
            b = self.button("", 14 + i % 3 * 112, 234 + i // 3 * 44, 108,
                            lambda checked=False, n=i: self.select(n), "")
            b.setCheckable(True)
            self.choices.append(b)
        self.day_buttons = []
        for i in range(42):
            b = self.button("", 0, 0, 48, lambda checked=False, n=i: self.open_day(n), "")
            b.setStyleSheet("QPushButton {background:transparent; border-radius:5px;}"
                            "QPushButton:hover, QPushButton:focus {background:#35bcd5ef;}")
            self.day_buttons.append(b)
        self.show_days()

    def show_days(self):
        self.view = "days"
        self.month_button.setText(MONTHS[self.month.month - 1])
        self.year_button.setText(str(self.month.year))
        self.month_button.show()
        self.year_button.show()
        for b in self.choices:
            b.hide()
        rows = weeks(self.month)
        edges = [247 + round(row * 156 / len(rows)) for row in range(len(rows) + 1)]
        self.day_cells = [
            (day, QRect(12 + col * 48, edges[row], 48, edges[row + 1] - edges[row]))
            for row, days in enumerate(rows)
            for col, day in enumerate(days) if day
        ]
        for b, (_, rect) in zip(self.day_buttons, self.day_cells):
            b.setGeometry(rect)
            b.show()
        for b in self.day_buttons[len(self.day_cells):]:
            b.hide()
        self.refresh_markers()

    def refresh_markers(self):
        try:
            self.markers = self.bubble.agenda.month_days(self.month)
        except Error:
            self.markers = set()
        if self.view == "days":
            for b, (day, _) in zip(self.day_buttons, self.day_cells):
                label = date_label(self.month.replace(day=day))
                if (day, "event") in self.markers:
                    label += " · Appuntamenti"
                if (day, "note") in self.markers:
                    label += " · Note"
                b.setAccessibleName(label)
                b.setToolTip(label)
        self.update()

    def open_day(self, index):
        self.open_agenda(day=self.month.replace(day=self.day_cells[index][0]))

    def open_agenda(self, checked=False, *, day=None):
        self.outside.stop()
        self.selected_day = day
        self.update()
        dialog = AgendaDialog(self, self.bubble.agenda, self.bubble.today, day,
                              self.bubble.agenda_changed, self.bubble.above())
        self.agenda_dialog = dialog
        try:
            dialog.exec()
        finally:
            self.agenda_dialog = None
            dialog.deleteLater()
            self.selected_day = None
            self.update()
            if self.isVisible():
                self.watch()
                self.bubble.lower_windows()

    def show_months(self):
        self.view = "months"
        self.page = self.month.year
        self.draw_choices()

    def show_years(self):
        self.view = "years"
        self.page = min(9988, max(1, self.month.year - 6))
        self.draw_choices()

    def draw_choices(self):
        self.month_button.hide()
        self.year_button.hide()
        for b in self.day_buttons:
            b.hide()
        for i, b in enumerate(self.choices):
            months = self.view == "months"
            b.setText(MONTHS[i] if months else str(self.page + i))
            b.setChecked((self.page == self.month.year and i + 1 == self.month.month)
                         if months else self.page + i == self.month.year)
            b.show()
        self.update()

    def select(self, index):
        if self.view == "months":
            self.month = date(self.page, index + 1, 1)
        else:
            self.month = self.month.replace(year=self.page + index)
        self.show_days()
        self.reload_photo()

    def button(self, label, x, y, width, callback, tip):
        b = QPushButton(label, self)
        b.setGeometry(x, y, width, 34)
        b.setCursor(Qt.PointingHandCursor)
        b.setAccessibleName(tip)
        b.clicked.connect(callback)
        return b

    def watch(self):
        self.pressed = self.input_state()
        self.outside.stop()
        if not self.pin.isChecked():
            self.outside.start()

    @staticmethod
    def input_state():
        return tuple(bool(desktop.key(k) & 0x8000) for k in (27, 1, 2))

    def check_outside(self):
        new = self.input_state()
        esc, left, right = [a and not b for a, b in zip(new, self.pressed)]
        self.pressed = new
        if esc or ((left or right) and desktop.pointer_window() not in self.bubble.handles()):
            self.hide()

    def hideEvent(self, event):
        self.outside.stop()
        super().hideEvent(event)

    def reset(self):
        self.month = self.bubble.today.replace(day=1)
        self.show_days()
        self.reload_photo()

    def reload_photo(self):
        settings = self.bubble.settings
        self.photo = QPixmap()
        if settings.value("random", False, bool):
            for path in self.rotation.candidates(self.month, self.bubble.today):
                try:
                    self.photo = QPixmap.fromImage(crop(load_image(path)))
                    break
                except (ValueError, OSError):
                    continue
        else:
            path = photo_path(settings, self.month.month)
            if path.is_file():
                try:
                    self.photo.loadFromData(path.read_bytes())
                except OSError:
                    pass
        self.update()

    def navigate(self, delta):
        if self.view != "days":
            step = 12 if self.view == "years" else 1
            self.page = max(1, min(10000 - step, self.page + step * delta))
            self.draw_choices()
            return
        self.month = shift(self.month, delta)
        self.show_days()
        self.reload_photo()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor("#91bcd5ef"), 1))
        p.setBrush(gradient(460, ("#f644607a", "#f51a3046", "#fa142739")))
        p.drawRoundedRect(1, 1, 358, 458, 21, 21)
        if self.photo.isNull():
            landscape(p, self.month.month)
        else:
            p.save()
            clip = QPainterPath()
            clip.addRoundedRect(10, 10, 340, 172, 14, 14)
            p.setClipPath(clip)
            p.setRenderHint(QPainter.SmoothPixmapTransform)
            p.drawPixmap(QRect(10, 10, 340, 172), self.photo)
            p.restore()
        if self.view != "days":
            title = str(self.page) if self.view == "months" else f"{self.page} – {self.page+11}"
            text(p, QRect(48, 188, 264, 36), title, 19, bold=True)
            p.end()
            return
        for col, name in enumerate("LUN MAR MER GIO VEN SAB DOM".split()):
            text(p, QRect(12 + col * 48, 227, 48, 20), name, 10, "#adc5d8", True)
        for day, rect in self.day_cells:
            current = self.month.replace(day=day)
            today = current == self.bubble.today
            color = "#ffbcb0" if current.weekday() == 6 else "#f5faff"
            if current == self.selected_day:
                p.setPen(QPen(QColor("#daefff"), 1))
                p.setBrush(Qt.NoBrush)
                p.drawRoundedRect(rect.adjusted(1, 1, -2, -2), 5, 5)
            if today:
                p.setPen(Qt.NoPen)
                p.setBrush(QColor("#9be2db"))
                p.drawEllipse(rect.center(), 13, 13)
                color = "#10293c"
            text(p, rect, str(day), 14, color, today)
            for kind, marker, offset in (("event", "#9be2db", 4), ("note", "#f7ca83", 10)):
                if (day, kind) in self.markers:
                    p.setPen(Qt.NoPen)
                    p.setBrush(QColor(marker))
                    p.drawEllipse(rect.x() + offset, rect.center().y() - 2, 4, 4)
        p.end()


class Bubble(Surface):
    def __init__(self, settings):
        super().__init__()
        self.settings = settings
        self.agenda = Agenda(Path(settings.fileName()).with_name("agenda.sqlite3"))
        try:
            migrate(settings)
        except OSError as exc:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(None, NAME, f"Importazione delle vecchie foto incompleta: {exc}")
        self.today = date.today()
        self.today_events = 0
        self.locked = settings.value("locked", False, bool)
        self.dragging = False
        self.origin = None
        self.setFixedSize(70, 70)
        self.setCursor(Qt.PointingHandCursor)
        self.panel = Panel(self)
        self.menu = QMenu()
        self.menu.addAction("Apri / chiudi calendario", self.toggle)
        self.menu.addAction("Impostazioni · Foto…", self.open_photos)
        self.menu.addAction("Impostazioni · Bolla…", self.open_bubble)
        self.lock_action = self.menu.addAction("Blocca posizione", self.toggle_lock)
        self.lock_action.setCheckable(True)
        self.lock_action.setChecked(self.locked)
        self.menu.addAction("Ripristina posizione", self.restore)
        self.menu.addSeparator()
        self.menu.addAction(f"{NAME}  {VERSION}").setEnabled(False)
        self.menu.addAction("RS ecosystem").setEnabled(False)
        self.menu.addAction("Esci", self.quit)
        self.tray = QSystemTrayIcon(self)
        self.tray.setContextMenu(self.menu)
        self.tray.activated.connect(self.tray_click)
        self.refresh_icon()
        self.refresh_badge()
        self.tray.show()
        self.clock = QTimer(self)
        self.clock.setTimerType(Qt.PreciseTimer)
        self.clock.timeout.connect(self.refresh)
        self.refresh()
        self.move(settings.value("position", self.default_pos(), QPoint))
        self.fit()
        for screen in QApplication.screens():
            self.connect_screen(screen)
        QApplication.instance().screenAdded.connect(self.connect_screen)
        QApplication.instance().screenRemoved.connect(self.fit)
        self.show()
        QTimer.singleShot(0, self.lower_windows)

    def open_photos(self):
        dialog = PhotoSettings(self.settings, self.panel.rotation, self.panel.reload_photo)
        dialog.exec()

    def open_bubble(self):
        dialog = BubbleSettings(self.settings, self.apply_bubble_settings)
        dialog.exec()

    def apply_bubble_settings(self):
        self.lower_windows()
        self.update()

    def quit(self):
        if self.panel.agenda_dialog is None:
            QApplication.quit()

    def above(self):
        return self.locked and self.settings.value("above", False, bool)

    def opacity(self, hovering):
        key, default = ("aboveOpacity", 50) if self.above() else ("desktopOpacity", 100)
        level = self.settings.value(key, default, int)
        if hovering and self.settings.value("hover", True, bool):
            level = 100
        self.setWindowOpacity(level / 100)

    def enterEvent(self, event):
        self.opacity(True)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.opacity(False)
        super().leaveEvent(event)

    def connect_screen(self, screen):
        screen.availableGeometryChanged.connect(self.fit)

    def handles(self):
        return {int(self.winId()), int(self.panel.winId())}

    def lower_windows(self):
        handles = self.handles()
        self.opacity(self.underMouse())
        above = self.above()
        for window in (self, self.panel):
            hwnd = int(window.winId())
            desktop.set_topmost(hwnd, above)
            if not above and window.isVisible():
                desktop.lower_to_desktop(hwnd, handles)

    def default_pos(self):
        r = QApplication.primaryScreen().availableGeometry()
        return QPoint(r.right() - 98, r.top() + 28)

    def restore(self):
        self.move(self.default_pos())
        self.fit()
        self.showNormal()
        self.lower_windows()
        self.save()

    def save(self):
        self.settings.setValue("position", self.pos())
        self.settings.setValue("locked", self.locked)
        self.settings.sync()

    def fit(self, *_):
        screen = QApplication.screenAt(self.geometry().center())
        if screen is None:
            self.move(self.default_pos())
            screen = QApplication.primaryScreen()
        a = screen.availableGeometry()
        self.move(clamp(self.x(), a.x(), a.width(), 70), clamp(self.y(), a.y(), a.height(), 70))
        self.panel.move(*placement(a.getRect(), (self.x(), self.y(), 70), (360, 460)))

    def toggle_lock(self):
        self.locked = not self.locked
        self.lock_action.setChecked(self.locked)
        self.panel.lock.setChecked(self.locked)
        self.save()
        self.lower_windows()
        self.update()

    def tray_click(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.showNormal()
            self.toggle()

    def toggle(self):
        if self.panel.agenda_dialog is not None:
            return
        if self.panel.isVisible() and not self.panel.isMinimized():
            self.panel.hide()
        else:
            self.refresh()
            if self.settings.value("random", False, bool) and self.settings.value("frequency", 0, int) == 3:
                self.panel.rotation.opening += 1
                self.settings.setValue("opening", self.panel.rotation.opening)
            self.panel.reset()
            self.fit()
            self.panel.showNormal()
            self.panel.watch()
        self.lower_windows()

    def refresh(self):
        stamp = datetime.now()
        self.clock.start((60 - stamp.second) * 1000 - stamp.microsecond // 1000 + 100)
        now = date.today()
        if now != self.today:
            follow = self.panel.month == self.today.replace(day=1)
            self.today = now
            if follow and self.panel.view == "days":
                self.panel.reset()
            else:
                self.panel.reload_photo()
            self.panel.update()
            self.refresh_icon()
            self.refresh_badge()

    def agenda_changed(self):
        self.panel.refresh_markers()
        self.refresh_badge()

    def refresh_badge(self):
        try:
            self.today_events = self.agenda.event_count(self.today)
        except Error:
            self.today_events = 0
        self.update()

    def refresh_icon(self):
        pix = QPixmap(64, 64)
        pix.fill(Qt.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#9be2db"))
        p.drawRoundedRect(1, 1, 62, 62, 16, 16)
        text(p, pix.rect(), str(self.today.day), 40, "#142739", True)
        p.end()
        self.tray.setIcon(QIcon(pix))
        self.tray.setToolTip(f"{NAME} · {self.today:%d/%m/%Y}")

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor("#c5e0f6ff"), 1.4))
        p.setBrush(gradient(70, ("#d255738f", "#dc162c45")))
        p.drawEllipse(1, 1, 68, 68)
        text(p, QRect(0, 6, 70, 39), str(self.today.day), 30, bold=True)
        text(p, QRect(0, 42, 70, 18), MONTHS[self.today.month-1][:3].upper(), 11, "#cbf9f4", True)
        if self.locked:
            p.setPen(QColor("#9be2db"))
            p.drawLine(31, 62, 39, 62)
        indicator = self.settings.value("agendaBadge", 1, int)
        if self.today_events and indicator:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor("#ffb982"))
            if indicator == 2:
                badge = QRect(50, 27, 18, 14)
                p.drawRoundedRect(badge, 7, 7)
                count = str(self.today_events) if self.today_events <= 99 else "99+"
                text(p, badge, count, 9, "#10293c", True)
            else:
                p.drawEllipse(55, 30, 8, 8)
        p.end()

    def mousePressEvent(self, event):
        if event.button() == Qt.RightButton:
            self.menu.popup(event.globalPosition().toPoint())
        elif event.button() == Qt.LeftButton:
            self.origin = event.globalPosition().toPoint()
            self.offset = self.origin - self.pos()
            self.dragging = False

    def mouseMoveEvent(self, event):
        if self.origin is None:
            return
        point = event.globalPosition().toPoint()
        if (point - self.origin).manhattanLength() >= QApplication.startDragDistance():
            self.dragging = True
        if self.dragging and not self.locked:
            self.move(point - self.offset)
            self.fit()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.origin is not None:
            self.origin = None
            if self.dragging:
                self.save()
            else:
                self.toggle()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName(NAME)
    app.setApplicationVersion(VERSION)
    app.setQuitOnLastWindowClosed(False)
    folder = Path(QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)).parent / DATA_FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    lock = QLockFile(str(folder / "widget.lock"))
    if not lock.tryLock(0):
        sys.exit(0)
    widget = Bubble(QSettings(str(folder / "preferences.ini"), QSettings.IniFormat))
    app.aboutToQuit.connect(lock.unlock)
    sys.exit(app.exec())
