import tempfile
import unittest
from datetime import date
from unittest.mock import patch
from pathlib import Path

from PySide6.QtCore import QSettings, Qt, QPoint
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QWidget

from calendar_app import Bubble
from photos import PhotoSettings, Framing, load_image, crop, store, photo_path, migrate
from rotation import Rotation, discover, period
from PySide6.QtGui import QImage, QColor
from PySide6.QtWidgets import QMessageBox
from model import placement, shift, weeks
import desktop


class CalendarTests(unittest.TestCase):
    def test_photos(self):
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            settings = QSettings(str(root / "test.ini"), QSettings.IniFormat)
            source = root / "Viaggi è"
            source.mkdir()
            dialog = PhotoSettings(settings, Rotation(settings, lambda: None), lambda: None)
            with patch("photos.QFileDialog.getExistingDirectory", return_value=str(source)):
                dialog.browse()
            self.assertEqual(QSettings(settings.fileName(), QSettings.IniFormat).value("photoFolder"), str(source))
            for name, color in [("02.png", "blue"), ("01.jpg", "red")]:
                pic = QImage(640, 480, QImage.Format_RGB32)
                pic.fill(QColor(color))
                self.assertTrue(pic.save(str(source / name)))
            with patch("photos.QMessageBox.question", return_value=QMessageBox.Yes):
                dialog.fill()
            self.assertGreater(load_image(dialog.path(1)).pixelColor(0, 0).red(), 240)
            self.assertFalse(dialog.tiles[0].icon().isNull())
            feb = dialog.path(2).read_bytes()
            with patch("photos.QFileDialog.getOpenFileName", return_value=(str(source / "02.png"), "")), \
                 patch.object(Framing, "exec", return_value=1):
                dialog.choose(1)
            (source / "02.png").unlink()
            self.assertEqual(load_image(dialog.path(1)).pixelColor(0, 0), QColor("blue"))
            self.assertEqual(dialog.path(2).read_bytes(), feb)
            dialog.mode.setCurrentIndex(1)
            self.assertTrue(settings.value("random", False, bool))
            for _ in range(40):
                if not dialog.rotation.timer.isActive():
                    break
                QTest.qWait(25)
            self.assertEqual(len(dialog.rotation.files), 1)
            dialog.mode.setCurrentIndex(0)
            self.assertFalse(dialog.tiles[0].icon().isNull())
            bad = source / "bad.jpg"
            bad.write_bytes(b"bad")
            with self.assertRaises(ValueError):
                load_image(bad)
            dialog.close()

    def test_rotation(self):
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            settings = QSettings(str(root / "test.ini"), QSettings.IniFormat)
            (root / "nested").mkdir()
            for n in range(12):
                (root / "nested" / f"{n}.jpg").touch()
            self.assertEqual(discover(tmp, False), [])
            rotation = Rotation(settings, lambda: None)
            rotation.files = discover(tmp, True)
            today = date(2026, 12, 22)
            def choices(r):
                return [next(r.candidates(today.replace(month=i), today)) for i in range(1, 13)]
            picks = choices(rotation)
            self.assertEqual(len(set(picks)), 12)
            again = Rotation(settings, lambda: None)
            again.files = rotation.files
            self.assertEqual(choices(again), picks)
            settings.setValue("shuffle", 1)
            self.assertNotEqual(choices(again), picks)
            self.assertEqual(period(1, today, 0), period(1, today.replace(day=21), 0))
            self.assertNotEqual(period(2, today, 0), period(2, today.replace(day=21), 0))
            self.assertNotEqual(period(3, today, 0), period(3, today, 1))

    def test_migration(self):
        with tempfile.TemporaryDirectory() as tmp:
            settings = QSettings(str(Path(tmp) / "test.ini"), QSettings.IniFormat)
            pic = QImage(340, 172, QImage.Format_RGB32)
            for year, color in [(date.today().year, "red"), (2099, "blue")]:
                pic.fill(QColor(color))
                old = Path(tmp) / "Foto" / str(year) / "01.png"
                store(pic, old)
            migrate(settings)
            self.assertEqual(load_image(photo_path(settings, 1)).pixelColor(0, 0), QColor("red"))
            self.assertTrue(old.exists())

    def test_crop(self):
        image = QImage(680, 172, QImage.Format_RGB32)
        image.fill(QColor("red"))
        for x in range(340, 680):
            for y in range(80, 92):
                image.setPixelColor(x, y, QColor("blue"))
        self.assertEqual(crop(image, 200, 1, .5).pixelColor(510, 258), QColor("blue"))
        self.assertEqual(crop(image, 200, 0, .5).pixelColor(510, 258), QColor("red"))

    def test_calendar(self):
        self.assertEqual(shift(date(2026, 12, 1), 1), date(2027, 1, 1))
        self.assertEqual(shift(date(2027, 1, 1), -1), date(2026, 12, 1))
        self.assertIn(29, weeks(date(2024, 2, 1))[-1])
        self.assertNotIn(29, weeks(date(2025, 2, 1))[-1])
        self.assertEqual(len(weeks(date(2026, 3, 1))), 6)

    def test_placement(self):
        for x in (-1920, 0, 1920):
            for dx in (0, 925, 1850):
                for dy in (0, 485, 970):
                    px, py = placement((x, 0, 1920, 1040), (x + dx, dy, 70), (360, 460))
                    self.assertTrue(x <= px <= x + 1560 and 0 <= py <= 580)
                    self.assertTrue(px + 360 <= x + dx or px >= x + dx + 70)

    @patch("desktop.key", return_value=0)
    def test_widget(self, key):
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as tmp:
            path = tmp + "/prefs.ini"
            work = QWidget()
            work.show()
            b = Bubble(QSettings(path, QSettings.IniFormat))
            QTest.qWait(150)
            QTest.mouseClick(b, Qt.LeftButton)
            QTest.qWait(150)
            self.assertTrue(b.panel.isVisible())
            image = QImage(340, 172, QImage.Format_RGB32)
            image.fill(QColor("green"))
            store(image, photo_path(b.settings, b.today.month))
            b.panel.reload_photo()
            self.assertFalse(b.panel.photo.isNull())
            b.panel.navigate(1)
            self.assertTrue(b.panel.photo.isNull())
            b.panel.reset()
            b.panel.month_button.click()
            b.panel.choices[1].click()
            self.assertEqual(b.panel.month.month, 2)
            b.panel.year_button.click()
            b.panel.navigate(1)
            b.panel.choices[0].click()
            self.assertEqual(b.panel.month, date(b.today.year + 6, 2, 1))
            b.panel.reset()
            self.assertFalse(b.panel.grab().isNull())
            chain = []
            handle = desktop.top(None)
            while handle and handle not in chain:
                chain.append(handle)
                handle = desktop.next_window(handle, 2)
            for h in b.handles():
                self.assertLess(chain.index(int(work.winId())), chain.index(h))
            b.panel.pin.click()
            self.assertFalse(b.panel.outside.isActive())
            b.panel.lock.click()
            style = desktop.api("GetWindowLongW", desktop.w.LONG, desktop.w.HWND, desktop.c.c_int)
            b.settings.setValue("above", True)
            b.lower_windows()
            self.assertTrue(style(int(b.winId()), -20) & 8)
            self.assertTrue(style(int(b.panel.winId()), -20) & 8)
            b.panel.pin.click()
            QTest.mouseClick(b, Qt.LeftButton)
            self.assertFalse(b.panel.isVisible())
            QTest.mouseClick(b, Qt.LeftButton)
            self.assertTrue(b.panel.isVisible())
            self.assertTrue(style(int(b.panel.winId()), -20) & 8)
            b.panel.pin.click()
            b.opacity(False)
            self.assertAlmostEqual(b.windowOpacity(), 0.5, places=2)
            self.assertTrue(QSettings(path, QSettings.IniFormat).value("locked", False, bool))
            for locked in [True, False]:
                start = b.pos()
                QTest.mousePress(b, Qt.LeftButton)
                QTest.mouseMove(b, QPoint(10, 55))
                QTest.mouseRelease(b, Qt.LeftButton, pos=QPoint(10, 55))
                self.assertEqual(start == b.pos(), locked)
                self.assertTrue(b.panel.isVisible())
                if locked:
                    b.toggle_lock()
                    self.assertFalse(style(int(b.winId()), -20) & 8)
                    self.assertFalse(style(int(b.panel.winId()), -20) & 8)
            with patch("calendar_app.date") as clock:
                clock.today.return_value = date(2028, 1, 1)
                b.refresh()
                self.assertEqual(b.panel.month, date(2028, 1, 1))
            b.panel.pin.click()
            with patch.object(b.panel, "input_state", return_value=(True, False, False)):
                b.panel.check_outside()
            self.assertFalse(b.panel.isVisible())
            b.tray.hide()
            b.close()
            work.close()
            app.processEvents()
