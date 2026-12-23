import tempfile
import unittest
from dataclasses import replace
from datetime import date
from pathlib import Path
from sqlite3 import IntegrityError
from unittest.mock import patch

from PySide6.QtCore import QDate, QSettings, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox

from agenda import Agenda, Entry
from agenda_dialog import AgendaDialog, EntryEditor
from calendar_app import Bubble


class AgendaTests(unittest.TestCase):
    def test_persistence_order_and_note_date_changes(self):
        day = date(2028, 2, 29)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "agenda.sqlite3"
            store = Agenda(path)
            for entry in (
                Entry("event", "Pomeriggio", day=day, start_minute=840, duration=60, color="#123456"),
                Entry("event", "Tutto il giorno", day=day, color="#123456"),
                Entry("event", "Mattina", day=day, start_minute=540, duration=30, color="#123456"),
                Entry("note", "Lista", "Caffè e tè"),
                Entry("note", "Ricordo", day=day),
            ):
                store.save(entry)
            with self.assertRaises(IntegrityError):
                store.save(Entry("event", "Non valida", color="#123456"))

            reopened = Agenda(path)
            self.assertEqual([e.title for e in reopened.entries(day)],
                             ["Tutto il giorno", "Mattina", "Pomeriggio", "Ricordo"])
            self.assertEqual(reopened.event_count(day), 3)
            self.assertEqual(reopened.month_days(day), {(29, "event"), (29, "note")})
            note, = reopened.entries(undated_only=True)
            store.save(replace(note, day=day))
            self.assertEqual(reopened.entries(undated_only=True), [])
            self.assertIn(replace(note, day=day), reopened.entries(day))
            store.save(replace(note, day=date(2028, 3, 1)))
            self.assertEqual(reopened.month_days(date(2028, 3, 1)), {(1, "note")})
            store.save(note)
            self.assertEqual(reopened.entries(undated_only=True), [note])
            store.delete(note)
            self.assertEqual([e.title for e in reopened.entries()], ["Ricordo"])

    @patch("desktop.key", return_value=0)
    def test_calendar_entry_points_and_indicators(self, key):
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as tmp:
            settings = QSettings(str(Path(tmp) / "prefs.ini"), QSettings.IniFormat)
            bubble = Bubble(settings)
            self.addCleanup(bubble.close)
            self.addCleanup(bubble.panel.close)
            self.addCleanup(bubble.tray.hide)
            QTest.mouseClick(bubble, Qt.LeftButton)
            panel = bubble.panel
            today = bubble.today
            button = panel.day_buttons[today.day - 1]

            def create_note(editor):
                self.assertFalse(editor.dated.isChecked())
                editor.title.setText("Nota libera")
                editor.body.setPlainText("Testo della nota")
                editor.accept()
                return editor.result()

            def show_notes(dialog):
                self.assertIsNone(dialog.day)
                self.assertFalse(panel.outside.isActive())
                dialog.undated.click()
                dialog.notes.add.click()
                self.assertEqual(dialog.notes.list.item(0).text(), "Senza data — Nota libera")
                dialog.notes.list.setCurrentRow(0)

                def assign_date(editor):
                    self.assertEqual(editor.body.toPlainText(), "Testo della nota")
                    editor.dated.setChecked(True)
                    editor.accept()
                    return editor.result()

                with patch.object(EntryEditor, "exec", new=assign_date):
                    dialog.notes.modify.click()
                self.assertEqual(dialog.notes.list.count(), 0)
                dialog.undated.click()
                self.assertEqual(dialog.notes.list.count(), 1)

            with patch.object(EntryEditor, "exec", new=create_note), \
                 patch.object(AgendaDialog, "exec", new=show_notes):
                QTest.mouseClick(panel.notes_button, Qt.LeftButton)
            self.assertEqual(bubble.today_events, 0)
            self.assertTrue(panel.outside.isActive())
            self.assertIn("Note", button.accessibleName())

            def create_event(editor):
                self.assertEqual(editor.day.date(), QDate(today.year, today.month, today.day))
                editor.title.setText("Evento")
                editor.all_day.setChecked(True)
                editor.accept()
                return editor.result()

            def show_day(dialog):
                self.assertEqual(dialog.day, today)
                self.assertEqual(panel.selected_day, today)
                self.assertFalse(panel.outside.isActive())
                self.assertEqual(dialog.notes.list.item(0).text(), "Nota libera")
                dialog.events.add.click()
                self.assertEqual(dialog.events.list.item(0).text(), "Intera giornata — Evento")

            with patch.object(EntryEditor, "exec", new=create_event), \
                 patch.object(AgendaDialog, "exec", new=show_day):
                QTest.mouseClick(button, Qt.LeftButton)
            self.assertEqual(bubble.today_events, 1)
            self.assertIn("Appuntamenti", button.accessibleName())
            self.assertIsNone(panel.selected_day)
            images = []
            for mode in (0, 1, 2):
                settings.setValue("agendaBadge", mode)
                images.append(bubble.grab().toImage())
            self.assertNotEqual(images[0], images[1])
            self.assertNotEqual(images[1], images[2])
            panel.navigate(1)
            self.assertEqual(bubble.today_events, 1)
            with patch("calendar_app.date") as clock:
                clock.today.return_value = date(2000, 1, 1)
                bubble.refresh()
            self.assertEqual(bubble.today_events, 0)
            app.processEvents()

    def test_cancel_keeps_unfinished_changes_until_confirmed(self):
        app = QApplication.instance() or QApplication([])
        with tempfile.TemporaryDirectory() as tmp:
            store = Agenda(Path(tmp) / "agenda.sqlite3")
            editor = EntryEditor(None, store, Entry("note"), date.today())
            editor.show()
            editor.title.setText("Bozza")
            with patch("agenda_dialog.QMessageBox.question", return_value=QMessageBox.No):
                QTest.keyClick(editor, Qt.Key_Escape)
                self.assertTrue(editor.isVisible())
                self.assertFalse(editor.close())
            with patch("agenda_dialog.QMessageBox.question", return_value=QMessageBox.Yes):
                self.assertTrue(editor.close())
            self.assertEqual(store.entries(), [])
