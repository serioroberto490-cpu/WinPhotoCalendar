from pathlib import Path
from datetime import date

from PySide6.QtCore import Qt, QSize, QStandardPaths, QSaveFile, QIODevice, QRect, QTimer
from PySide6.QtGui import QImageReader, QPixmap, QIcon
from PySide6.QtWidgets import (QDialog, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
                               QGridLayout, QComboBox, QCheckBox, QToolButton, QFileDialog, QLineEdit,
                               QMessageBox, QSlider)

from model import MONTHS, NAME, VERSION


from rotation import FREQUENCIES, discover
STYLE = """
QDialog {background:#142739;}
QWidget {font:14px 'Segoe UI'; color:#eff6fc;}
QLabel#title {font-size:21px; font-weight:600;}
QLabel#muted {color:#b4cbdc; font-size:12px;}
QComboBox QAbstractItemView {background:#243c51; selection-background-color:#496884;}
QPushButton, QToolButton, QComboBox, QLineEdit {
  border:1px solid #405971; background:#243c51; border-radius:8px; padding:7px;}
QPushButton:hover, QToolButton:hover {background:#34546e; border-color:#92dfd5;}
QPushButton#primary {background:#9be2db; color:#10293c; font-weight:600;}
QPushButton#primary:hover {background:#c2faf3;}
QPushButton:disabled {color:#8294a5;}
QMessageBox, QFileDialog {background:#243c51;}
"""


def photo_path(settings, month):
    return Path(settings.fileName()).parent / "Foto" / "Mensili" / f"{month:02}.png"


def migrate(settings):
    root = photo_path(settings, 1).parent.parent
    if not root.is_dir() or settings.value("monthlyMigrated", False, bool):
        return
    current = date.today().year
    years = sorted((p for p in root.iterdir() if p.name.isdecimal() and p.is_dir()),
                   key=lambda p: (int(p.name) == current, int(p.name)), reverse=True)
    for month in range(1, 13):
        target = photo_path(settings, month)
        if target.exists():
            continue
        for year in years:
            old = year / target.name
            if old.is_file():
                try:
                    store(load_image(old), target)
                    break
                except ValueError:
                    continue
    settings.setValue("monthlyMigrated", True)


def load_image(path):
    reader = QImageReader(str(path))
    reader.setAutoTransform(True)
    size = reader.size()
    if size.isValid() and max(size.width(), size.height()) > 3000:
        reader.setScaledSize(size.scaled(3000, 3000, Qt.KeepAspectRatio))
    image = reader.read()
    if image.isNull():
        raise ValueError(f"{path.name}: immagine illeggibile o troppo grande.")
    return image


def crop(image, zoom=100, x=0.5, y=0.5):
    width, height = image.width(), image.height()
    scale = min(width / 340, height / 172) * 100 / zoom
    w, h = max(1, round(340 * scale)), max(1, round(172 * scale))
    rect = QRect(round((width - w) * x), round((height - h) * y), w, h)
    return image.copy(rect).scaled(1020, 516, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)


def store(image, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    output = QSaveFile(str(target))
    if not output.open(QIODevice.WriteOnly) or not image.save(output, "PNG") or not output.commit():
        raise OSError(f"Impossibile salvare {target.name}: {output.errorString()}")


def label(value, kind="muted"):
    widget = QLabel(value)
    widget.setObjectName(kind)
    return widget


def button(value, callback, primary=False):
    widget = QPushButton(value)
    widget.setAutoDefault(False)
    widget.clicked.connect(callback)
    if primary:
        widget.setObjectName("primary")
    return widget


class Framing(QDialog):
    def __init__(self, parent, image, title):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.image = image
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        self.preview = QLabel()
        layout.addWidget(self.preview)
        self.sliders = []
        for caption, low, high, value in (("Zoom", 100, 300, 100),
                                          ("Orizzontale", 0, 100, 50),
                                          ("Verticale", 0, 100, 50)):
            row = QHBoxLayout()
            row.addWidget(QLabel(caption))
            slider = QSlider(Qt.Horizontal)
            slider.setRange(low, high)
            slider.setValue(value)
            self.sliders.append(slider)
            slider.valueChanged.connect(self.render)
            row.addWidget(slider)
            layout.addLayout(row)
        actions = QHBoxLayout()
        actions.addWidget(button("Annulla", self.reject))
        actions.addWidget(button("Salva foto", self.accept, True))
        layout.addLayout(actions)
        self.render()

    def render(self):
        zoom, x, y = [s.value() for s in self.sliders]
        self.result_image = crop(self.image, zoom, x / 100, y / 100)
        self.preview.setPixmap(QPixmap.fromImage(self.result_image).scaled(
            510, 258, Qt.IgnoreAspectRatio, Qt.SmoothTransformation))


class PhotoSettings(QDialog):
    def __init__(self, settings, rotation, changed):
        super().__init__()
        self.settings = settings
        self.changed = changed
        self.rotation = rotation
        self.setWindowTitle("Impostazioni · Foto")
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 14)
        layout.setSpacing(10)
        header = QHBoxLayout()
        header.addWidget(label("Le foto del calendario", "title"), 1)
        self.mode = QComboBox()
        self.mode.addItems(["Personalizzata", "Casuale"])
        self.mode.setCurrentIndex(int(settings.value("random", False, bool)))
        header.addWidget(self.mode)
        layout.addLayout(header)
        layout.addWidget(label("Cartella di origine  ·  Gli originali restano invariati"))
        row = QHBoxLayout()
        default = QStandardPaths.writableLocation(QStandardPaths.PicturesLocation)
        self.folder = QLineEdit(settings.value("photoFolder", default))
        self.folder.setPlaceholderText("Seleziona una cartella")
        self.folder.setReadOnly(True)
        row.addWidget(self.folder, 1)
        row.addWidget(button("Sfoglia…", self.browse))
        layout.addLayout(row)
        options = QHBoxLayout()
        self.recursive = QCheckBox("Includi sottocartelle")
        self.recursive.setChecked(settings.value("recursive", False, bool))
        options.addWidget(self.recursive)
        options.addStretch()
        self.frequency = QComboBox()
        self.frequency.addItems(FREQUENCIES)
        self.frequency.setCurrentIndex(settings.value("frequency", 0, int))
        options.addWidget(self.frequency)
        layout.addLayout(options)
        self.hint = QLabel()
        layout.addWidget(self.hint)
        grid = QGridLayout()
        layout.addLayout(grid)
        self.tiles = []
        for i in range(12):
            tile = QToolButton()
            tile.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            tile.setIconSize(QSize(136, 69))
            tile.setFixedSize(156, 108)
            tile.clicked.connect(lambda checked=False, month=i+1: self.choose(month))
            self.tiles.append(tile)
            grid.addWidget(tile, i // 4, i % 4)
        actions = QHBoxLayout()
        self.fill_button = button("Riempi mesi vuoti dalla cartella…", self.fill)
        actions.addWidget(self.fill_button)
        self.shuffle_button = button("Rimescola", self.shuffle)
        actions.addWidget(self.shuffle_button)
        actions.addStretch()
        actions.addWidget(button("Chiudi", self.accept, True))
        layout.addLayout(actions)
        footer = label(f"{NAME}  {VERSION}   ·   RS ecosystem")
        footer.setAlignment(Qt.AlignCenter)
        layout.addWidget(footer)
        self.setMinimumWidth(690)
        self.mode.currentIndexChanged.connect(self.apply)
        self.recursive.toggled.connect(self.apply)
        self.frequency.currentIndexChanged.connect(self.apply)
        self.status_timer = QTimer(self, interval=200)
        self.status_timer.timeout.connect(self.status)
        self.update_tiles()

    def status(self):
        self.hint.setText(self.rotation.status + "\nLe foto casuali vengono lette dalla cartella di origine.")
        if not self.rotation.timer.isActive():
            self.status_timer.stop()

    def apply(self):
        self.settings.setValue("photoFolder", self.folder.text())
        self.settings.setValue("recursive", self.recursive.isChecked())
        self.settings.setValue("random", bool(self.mode.currentIndex()))
        self.settings.setValue("frequency", self.frequency.currentIndex())
        self.settings.sync()
        self.rotation.scan()
        self.update_tiles()
        QTimer.singleShot(0, self.adjustSize)
        self.changed()

    def shuffle(self):
        self.settings.setValue("shuffle", self.settings.value("shuffle", 0, int) + 1)
        self.apply()

    def path(self, month):
        return photo_path(self.settings, month)

    def update_tiles(self):
        auto = bool(self.mode.currentIndex())
        self.frequency.setVisible(auto)
        self.shuffle_button.setVisible(auto)
        self.fill_button.setVisible(not auto)
        for tile in self.tiles:
            tile.setVisible(not auto)
        if auto:
            self.status_timer.start()
            self.status()
            return
        self.status_timer.stop()
        self.hint.setText("Scegli una foto per ogni mese. Le scelte valgono per tutti gli anni.")
        for n, tile in enumerate(self.tiles, 1):
            path = self.path(n)
            pic = QPixmap(str(path)) if path.is_file() else QPixmap()
            tile.setIcon(QIcon(pic))
            tile.setText(("+  " if pic.isNull() else "") + MONTHS[n-1])

    def browse(self):
        selected = QFileDialog.getExistingDirectory(self, "Cartella delle foto", self.folder.text())
        if selected:
            self.folder.setText(str(Path(selected)))
            self.apply()

    def choose(self, month):
        title = MONTHS[month-1]
        selected, _ = QFileDialog.getOpenFileName(self, title, self.folder.text(),
                                                  "Foto (*.jpg *.jpeg *.png *.bmp *.webp)")
        if not selected:
            return
        try:
            editor = Framing(self, load_image(Path(selected)), title)
            if editor.exec():
                store(editor.result_image, self.path(month))
                self.update_tiles()
                self.changed()
        except (ValueError, OSError) as exc:
            QMessageBox.warning(self, "Foto", str(exc))

    def fill(self):
        if not self.folder.text():
            self.browse()
            if not self.folder.text():
                return
        months = [m for m in range(1, 13) if not self.path(m).exists()]
        if not months:
            QMessageBox.information(self, "Foto", "Tutti i mesi hanno già una foto.")
            return
        try:
            files = discover(self.folder.text(), self.recursive.isChecked())
        except OSError:
            QMessageBox.warning(self, "Foto", "Cartella non accessibile. Scegline un'altra.")
            return
        if not files:
            QMessageBox.information(self, "Foto", "Nessuna foto trovata nella cartella.")
            return
        pairs = list(zip(months, files))
        plan = "\n".join(f"{MONTHS[m-1]}  ·  {p.name}" for m, p in pairs)
        if QMessageBox.question(self, "Importa · Tutti gli anni",
                                "Importare con ritaglio centrale?\n\n" + plan) != QMessageBox.Yes:
            return
        errors = []
        for month, path in pairs:
            try:
                store(crop(load_image(path)), self.path(month))
            except (ValueError, OSError) as exc:
                errors.append(str(exc))
        self.update_tiles()
        self.changed()
        if errors:
            QMessageBox.warning(self, "Foto non importate", "\n".join(errors))


class BubbleSettings(QDialog):
    def __init__(self, settings, changed):
        super().__init__()
        self.setWindowTitle("Impostazioni · Bolla")
        self.setStyleSheet(STYLE)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 18, 22, 14)
        layout.setSpacing(14)
        layout.addWidget(label("Quando la bolla è bloccata", "title"))
        self.mode = QComboBox()
        self.mode.addItems(["Sul desktop, dietro le applicazioni", "Sempre in primo piano"])
        self.mode.setCurrentIndex(int(settings.value("above", False, bool)))
        layout.addWidget(self.mode)
        layout.addWidget(label("Il calendario aperto segue la bolla, anche se fissato."))
        layout.addWidget(label("Appuntamenti di oggi sulla bolla", "title"))
        self.badge = QComboBox()
        self.badge.addItems(["Nessun indicatore", "Punto colorato", "Conteggio"])
        indicator = settings.value("agendaBadge", 1, int)
        self.badge.setCurrentIndex(indicator if 0 <= indicator < self.badge.count() else 1)
        layout.addWidget(self.badge)
        self.sliders = []
        for key, title, default in [("desktopOpacity", "Opacità sul desktop", 100),
                                    ("aboveOpacity", "Opacità in primo piano", 50)]:
            row = QHBoxLayout()
            caption = QLabel(title)
            row.addWidget(caption)
            slider = QSlider(Qt.Horizontal)
            slider.setRange(20, 100)
            slider.setValue(settings.value(key, default, int))
            row.addWidget(slider)
            value = QLabel(f"{slider.value()}%")
            value.setMinimumWidth(42)
            slider.valueChanged.connect(lambda v, out=value: out.setText(f"{v}%"))
            row.addWidget(value)
            layout.addLayout(row)
            self.sliders.append((key, slider))
        self.hover = QCheckBox("Aumenta la visibilità al passaggio del mouse")
        self.hover.setChecked(settings.value("hover", True, bool))
        layout.addWidget(self.hover)
        def save():
            settings.setValue("above", bool(self.mode.currentIndex()))
            settings.setValue("hover", self.hover.isChecked())
            settings.setValue("agendaBadge", self.badge.currentIndex())
            for key, slider in self.sliders:
                settings.setValue(key, slider.value())
            settings.sync()
            changed()
            self.accept()
        actions = QHBoxLayout()
        actions.addWidget(button("Annulla", self.reject))
        actions.addWidget(button("Salva", save, True))
        layout.addLayout(actions)
        footer = label(f"{NAME}  {VERSION}   ·   RS ecosystem")
        footer.setAlignment(Qt.AlignCenter)
        layout.addWidget(footer)
