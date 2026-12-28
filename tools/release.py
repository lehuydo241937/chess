import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build/itch"


def main():
    version = re.search(r'config/version="(\d+\.\d+\.\d+)"', (ROOT / "project.godot").read_text(encoding="utf-8"))[1]
    target = BUILD / f"ChessWar-v{version}.zip"
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for name in ("ChessWar.exe", "LICENSES.txt"):
            z.write(BUILD / name, f"ChessWar/{name}")
    with zipfile.ZipFile(target) as z:
        broken = z.testzip()
    print(target, target.stat().st_size, "bytes,", f"broken: {broken}" if broken else "all files intact")


if __name__ == "__main__":
    main()
