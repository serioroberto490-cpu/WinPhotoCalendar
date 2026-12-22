"""Local photo discovery and reproducible rotation."""
import os
import random
from pathlib import Path
from threading import Thread
from queue import SimpleQueue

from PySide6.QtCore import QTimer

FORMATS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
FREQUENCIES = ["Ogni mese", "Ogni settimana", "Ogni giorno", "A ogni apertura"]


def discover(folder, recursive):
    paths = []
    if folder:
        for root, dirs, names in os.walk(folder):
            if not recursive:
                dirs.clear()
            else:
                dirs[:] = [d for d in dirs if not os.path.isjunction(os.path.join(root, d))]
            for name in names:
                if Path(name).suffix.lower() in FORMATS:
                    paths.append(Path(root) / name)
    return sorted(paths, key=lambda p: str(p).casefold())


def period(frequency, today, opening):
    return (0, (today.toordinal() - 1) // 7, today.toordinal(), opening)[frequency]


class Rotation:
    def __init__(self, settings, changed):
        self.settings = settings
        self.changed = changed
        self.files = []
        self.order_key = None
        self.opening = settings.value("opening", 0, int)
        self.status = ""
        self.timer = QTimer(interval=100)
        self.timer.timeout.connect(self.finish)
        self.scan()

    def scan(self):
        self.timer.stop()
        self.files = []
        self.order_key = None
        self.status = ""
        if not self.settings.value("random", False, bool):
            return
        folder = self.settings.value("photoFolder", "")
        recursive = self.settings.value("recursive", False, bool)
        if not folder:
            self.status = "Scegli una cartella con Sfoglia…"
            return
        self.status = "Ricerca delle foto…"
        self.results = SimpleQueue()

        def worker(results):
            results.put(discover(folder, recursive))

        Thread(target=worker, args=(self.results,), daemon=True).start()
        self.timer.start()

    def finish(self):
        if self.results.empty():
            return
        self.timer.stop()
        self.files = self.results.get()
        self.status = (f"Foto trovate: {len(self.files)}" if self.files
                       else "Nessuna foto trovata. Verifica la cartella.")
        self.changed()

    def candidates(self, month, today):
        if not self.files:
            return
        key = (month.year, self.settings.value("shuffle", 0, int))
        if self.order_key != key:
            self.order_key = key
            self.order = self.files.copy()
            if not self.settings.contains("photoSeed"):
                self.settings.setValue("photoSeed", random.randrange(1 << 30))
            seed = self.settings.value("photoSeed", 0, int)
            random.Random(f"{seed}/{key[0]}/{key[1]}").shuffle(self.order)
        offset = period(self.settings.value("frequency", 0, int), today, self.opening)
        start = month.month - 1 + offset
        for i in range(len(self.order)):
            yield self.order[(start + i) % len(self.order)]
