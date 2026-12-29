import re
import struct
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build/itch"
SMALLEST_ICON = 50_000


def has_icon(exe):
    with exe.open("rb") as f:
        head = f.read(4096)
    return struct.unpack_from("<I", head, head.index(b".rsrc") + 16)[0] >= SMALLEST_ICON


def put_away(target):
    if not target.exists():
        return
    made = time.strftime("%Y-%m-%d-%H%M%S", time.localtime(target.stat().st_mtime))
    folder = target.parent / "old" / made
    folder.mkdir(parents=True)
    target.rename(folder / target.name)
    print("the earlier one is now", folder / target.name)


def version():
    return re.search(r'config/version="(\d+\.\d+\.\d+)"', (ROOT / "project.godot").read_text(encoding="utf-8"))[1]


def main():
    target = BUILD / f"ChessWar-v{version()}.zip"
    if not has_icon(BUILD / "ChessWar.exe"):
        raise SystemExit("ChessWar.exe has no icon. Build it again, and never two versions at the same time.")
    put_away(target)
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
        for name in ("ChessWar.exe", "LICENSES.txt"):
            z.write(BUILD / name, f"ChessWar/{name}")
    with zipfile.ZipFile(target) as z:
        broken = z.testzip()
    print(target, target.stat().st_size, "bytes,", f"broken: {broken}" if broken else "all files intact")


if __name__ == "__main__":
    main()
