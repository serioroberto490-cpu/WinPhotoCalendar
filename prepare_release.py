"""Verify and archive the already compiled Windows setup; never build or publish."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from model import NAME, VERSION


def prepare(root):
    name = f"{NAME}-Setup-{VERSION}.exe"
    setup = root / "build" / "setup" / name
    version = subprocess.check_output(
        ["powershell.exe", "-NoProfile", "-Command",
         f"(Get-Item -LiteralPath 'build/setup/{name}').VersionInfo.ProductVersion"],
        cwd=root, text=True).strip()
    if version != VERSION:
        raise ValueError(f"Versione setup {version!r}, attesa {VERSION}")
    data = setup.read_bytes()
    digest = sha256(data).hexdigest()
    manifest = dict(version=VERSION, installer=name, sha256=digest,
                    size_bytes=len(data), source_commit=None)
    files = {name: data, name + ".sha256": f"{digest}  {name}\n".encode(),
             "release.json": (json.dumps(manifest, indent=2) + "\n").encode()}
    folder = root / "dist" / "releases" / f"v{VERSION}"
    if folder.exists():
        for file, payload in files.items():
            path = folder / file
            if not path.is_file() or path.read_bytes() != payload:
                raise FileExistsError(f"Archivio differente o incompleto: {path}")
    else:
        folder.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=folder.parent) as temp:
            stage = Path(temp) / folder.name
            stage.mkdir()
            for file, payload in files.items():
                (stage / file).write_bytes(payload)
            if sha256((stage / name).read_bytes()).hexdigest() != digest:
                raise OSError("Checksum della copia non valido")
            stage.rename(folder)
    print(folder, digest)


if __name__ == "__main__":
    prepare(Path(__file__).resolve().parent)
