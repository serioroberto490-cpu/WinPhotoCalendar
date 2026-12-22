"""Build only the local test portable from the project root."""
from pathlib import Path
import subprocess
import sys

from PySide6.QtGui import QImage, QColor, QPainter
from PySide6.QtCore import Qt
from model import NAME, VERSION

build = Path("build")
build.mkdir(exist_ok=True)
icon = build / "calendar.ico"
image = QImage(128, 128, QImage.Format_ARGB32)
image.fill(Qt.transparent)
p = QPainter(image)
p.setRenderHint(QPainter.Antialiasing)
p.setPen(Qt.NoPen)
p.setBrush(QColor("#19344f"))
p.drawRoundedRect(4, 14, 120, 110, 26, 26)
p.setBrush(QColor("#93e7dc"))
for x in (31, 85):
    p.drawRoundedRect(x, 4, 12, 27, 6, 6)
for i in range(6):
    p.setBrush(QColor("#ffb391" if i == 4 else "#d7f6ff"))
    p.drawEllipse(26 + i % 3 * 30, 48 + i // 3 * 30, 16, 16)
p.end()
if not image.save(str(icon)):
    raise RuntimeError("Creazione icona non riuscita")

version = tuple(map(int, VERSION.split("."))) + (0,)
info = build / "version.txt"
info.write_text(f"""VSVersionInfo(
 ffi=FixedFileInfo(filevers={version}, prodvers={version}, mask=63, flags=0,
 OS=0x40004, fileType=1, subtype=0, date=(0,0)),
 kids=[StringFileInfo([StringTable('041004B0', [
 StringStruct('ProductName', '{NAME}'), StringStruct('FileDescription', '{NAME}'),
 StringStruct('CompanyName', 'RS ecosystem'), StringStruct('FileVersion', '{VERSION}'),
 StringStruct('ProductVersion', '{VERSION}')])]),
 VarFileInfo([VarStruct('Translation', [1040, 1200])])])""", encoding="utf-8")
subprocess.run([sys.executable, "-m", "PyInstaller", "--onefile", "--windowed",
                "--noconfirm", "--name", NAME, "--specpath", "build",
                "--icon", str(icon.resolve()), "--version-file", str(info.resolve()),
                "calendar_app.py"], check=True)
