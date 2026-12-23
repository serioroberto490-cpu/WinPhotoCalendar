from datetime import date
from sqlite3 import Error

from PySide6.QtCore import QDate, Qt, QTime
from PySide6.QtGui import QColor, QIcon, QPixmap
from PySide6.QtWidgets import (
    QCheckBox, QColorDialog, QDateEdit, QDialog, QFormLayout, QGroupBox, QHBoxLayout,
    QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QPlainTextEdit,
    QPushButton, QSpinBox, QTimeEdit, QVBoxLayout,
)

from agenda import Entry
from model import MONTHS


def date_label(day):
    return f"{day.day} {MONTHS[day.month - 1].lower()} {day.year}"


def color_icon(color):
    pixmap = QPixmap(12, 12)
    pixmap.fill(QColor(color))
    return QIcon(pixmap)


class EntryEditor(QDialog):
    def __init__(self, parent, store, entry, today):
        super().__init__(parent)
        self.store = store
        self.entry = entry
        note = entry.kind == "note"
        self.setWindowTitle("Nota" if note else "Appuntamento")
        form = QFormLayout(self)
        self.title = QLineEdit(entry.title)
        self.body = QPlainTextEdit(entry.body)
        form.addRow("&Titolo", self.title)
        form.addRow("T&esto" if note else "&Descrizione", self.body)
        initial = entry.day or today
        self.day = QDateEdit()
        self.day.setDisplayFormat("dd/MM/yyyy")
        self.day.setCalendarPopup(True)
        self.day.setDateRange(QDate(1, 1, 1), QDate(9999, 12, 31))
        self.day.setDate(QDate(initial.year, initial.month, initial.day))
        if note:
            self.dated = QCheckBox("Associa a una data")
            self.dated.setChecked(entry.day is not None)
            self.dated.toggled.connect(self.day.setEnabled)
            self.day.setEnabled(self.dated.isChecked())
            form.addRow(self.dated)
        form.addRow("D&ata", self.day)
        if not note:
            self.all_day = QCheckBox("Intera giornata")
            self.all_day.setChecked(entry.start_minute is None and entry.id is not None)
            self.time = QTimeEdit()
            self.time.setDisplayFormat("HH:mm")
            hour, minute = divmod(entry.start_minute if entry.start_minute is not None else 540, 60)
            self.time.setTime(QTime(hour, minute))
            self.duration = QSpinBox()
            self.duration.setRange(1, 1440)
            self.duration.setSuffix(" min")
            self.duration.setValue(entry.duration or 60)
            for widget in (self.time, self.duration):
                widget.setDisabled(self.all_day.isChecked())
                self.all_day.toggled.connect(widget.setDisabled)
            self.color = entry.color or "#51bfb3"
            self.color_button = QPushButton("Scegli…")
            self.color_button.setIcon(color_icon(self.color))
            self.color_button.clicked.connect(self.choose_color)
            form.addRow(self.all_day)
            form.addRow("&Ora", self.time)
            form.addRow("Du&rata", self.duration)
            form.addRow("&Colore", self.color_button)
        actions = QHBoxLayout()
        actions.addStretch()
        cancel = QPushButton("Annulla")
        cancel.clicked.connect(self.reject)
        actions.addWidget(cancel)
        save = QPushButton("Salva")
        save.clicked.connect(self.accept)
        save.setDefault(True)
        actions.addWidget(save)
        form.addRow(actions)
        self.initial = self.draft()
        self.title.setFocus()
        self.resize(420, self.sizeHint().height())

    def choose_color(self):
        color = QColorDialog.getColor(QColor(self.color), self, "Colore appuntamento")
        if color.isValid():
            self.color = color.name()
            self.color_button.setIcon(color_icon(self.color))

    def draft(self):
        selected = self.day.date()
        day = date(selected.year(), selected.month(), selected.day())
        title, body = self.title.text(), self.body.toPlainText()
        if self.entry.kind == "note":
            return Entry("note", title, body, day if self.dated.isChecked() else None,
                         id=self.entry.id)
        start = duration = None
        if not self.all_day.isChecked():
            time = self.time.time()
            start = time.hour() * 60 + time.minute()
            duration = self.duration.value()
        return Entry("event", title, body, day, start, duration, self.color, self.entry.id)

    def accept(self):
        self.title.setText(self.title.text().strip())
        if not self.title.text():
            QMessageBox.warning(self, "Titolo mancante", "Inserisci un titolo.")
            self.title.setFocus()
            return
        try:
            self.store.save(self.draft())
        except Error as exc:
            QMessageBox.warning(self, "Salvataggio non riuscito", str(exc))
            return
        super().accept()

    def reject(self):
        if self.draft() != self.initial and QMessageBox.question(
            self, "Modifiche non salvate", "Vuoi chiudere senza salvare?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        ) != QMessageBox.Yes:
            return
        super().reject()


class EntryList(QGroupBox):
    def __init__(self, title, new_label, edit, delete, new):
        super().__init__(title)
        self.entries = []
        self.list = QListWidget()
        self.list.setAccessibleName(title)
        self.list.itemActivated.connect(lambda _: edit(self.current()))
        self.empty = QLabel("Nessuna voce.")
        self.modify = QPushButton("Apri / modifica…")
        self.modify.clicked.connect(lambda: edit(self.current()))
        self.remove = QPushButton("Elimina…")
        self.remove.clicked.connect(lambda: delete(self.current()))
        self.list.currentRowChanged.connect(self.selection_changed)
        self.add = QPushButton(new_label)
        self.add.clicked.connect(new)
        actions = QHBoxLayout()
        for button in (self.add, self.modify, self.remove):
            actions.addWidget(button)
        layout = QVBoxLayout(self)
        layout.addWidget(self.list)
        layout.addWidget(self.empty)
        layout.addLayout(actions)
        self.selection_changed(-1)

    def current(self):
        return self.entries[self.list.currentRow()]

    def selection_changed(self, row):
        self.modify.setEnabled(row >= 0)
        self.remove.setEnabled(row >= 0)

    def populate(self, entries, show_date):
        self.list.clear()
        self.entries = entries
        for entry in entries:
            detail = ""
            if entry.kind == "event":
                if entry.start_minute is None:
                    detail = "Intera giornata"
                else:
                    hour, minute = divmod(entry.start_minute, 60)
                    detail = f"{hour:02}:{minute:02} · {entry.duration} min"
            elif show_date:
                detail = date_label(entry.day) if entry.day else "Senza data"
            caption = f"{detail} — {entry.title}" if detail else entry.title
            item = QListWidgetItem(caption)
            if entry.color:
                item.setIcon(color_icon(entry.color))
            self.list.addItem(item)
        self.empty.setVisible(not entries)


class AgendaDialog(QDialog):
    def __init__(self, parent, store, today, day, changed, topmost):
        super().__init__(parent)
        if topmost:
            self.setWindowFlag(Qt.WindowStaysOnTopHint)
        self.store = store
        self.today = today
        self.day = day
        self.changed = changed
        self.setWindowTitle(f"Agenda · {date_label(day)}" if day else "Note")
        layout = QVBoxLayout(self)
        self.error = QLabel()
        self.error.setTextFormat(Qt.PlainText)
        self.error.setWordWrap(True)
        layout.addWidget(self.error)
        if day:
            self.events = EntryList("Appuntamenti", "Nuovo appuntamento…", self.edit, self.delete,
                                    lambda: self.edit(Entry("event", day=day)))
            layout.addWidget(self.events)
        else:
            self.undated = QCheckBox("Senza data")
            self.undated.toggled.connect(self.reload)
            layout.addWidget(self.undated)
        self.notes = EntryList("Note", "Nuova nota…", self.edit, self.delete,
                               lambda: self.edit(Entry("note", day=day)))
        layout.addWidget(self.notes)
        close = QPushButton("Chiudi")
        close.clicked.connect(self.reject)
        layout.addWidget(close, alignment=Qt.AlignRight)
        self.reload()
        self.resize(490, 470 if day else 350)

    def reload(self):
        message = ""
        try:
            undated = self.day is None and self.undated.isChecked()
            entries = self.store.entries(self.day, undated_only=undated)
        except (Error, ValueError) as exc:
            entries = []
            message = f"Impossibile leggere l’archivio: {exc}"
        self.error.setText(message)
        self.error.setVisible(bool(message))
        self.notes.populate([entry for entry in entries if entry.kind == "note"], self.day is None)
        self.notes.add.setEnabled(not message)
        if self.day:
            self.events.populate([entry for entry in entries if entry.kind == "event"], False)
            self.events.add.setEnabled(not message)

    def edit(self, entry):
        editor = EntryEditor(self, self.store, entry, self.today)
        result = editor.exec()
        editor.deleteLater()
        if result == QDialog.Accepted:
            self.reload()
            self.changed()

    def delete(self, entry):
        if QMessageBox.question(
            self, "Elimina voce", "Vuoi eliminare la voce selezionata?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        ) != QMessageBox.Yes:
            return
        try:
            self.store.delete(entry)
        except Error as exc:
            QMessageBox.warning(self, "Eliminazione non riuscita", str(exc))
            return
        self.reload()
        self.changed()
