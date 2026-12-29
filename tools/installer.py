import argparse
import hashlib
import os
import re
import shutil
import subprocess
import tempfile
import time
import winreg
from pathlib import Path

from PIL import Image, ImageOps

from release import ROOT, has_icon, put_away, version

BUILD = ROOT / "build"
GAME = BUILD / "ChessWar.exe"
LICENSES = BUILD / "itch/LICENSES.txt"
PICTURES = BUILD / "installer"
SCRIPT = ROOT / "tools/installer.iss"
ART = ROOT / "art/cover"
USUAL = Path(os.environ["LOCALAPPDATA"]) / "Programs/Inno Setup 6/ISCC.exe"
REMOVABLE = r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
SILENT = ["/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART"]


def pictures():
    PICTURES.mkdir(parents=True, exist_ok=True)
    icon = Image.open(ART / "icon.png").convert("RGBA")
    icon.save(PICTURES / "icon.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)])
    icon.resize((256, 256), Image.LANCZOS).save(PICTURES / "small.png")
    ImageOps.fit(Image.open(ART / "war_tall.jpg").convert("RGB"), (492, 942), Image.LANCZOS).save(PICTURES / "large.png")


def build(compiler, server):
    for needed in (GAME, LICENSES):
        if not needed.exists():
            raise SystemExit(f"{needed} is missing. README.md, \"Building the game\", tells how to make it.")
    if not has_icon(GAME):
        raise SystemExit("ChessWar.exe has no icon. Build it again, and never two versions at the same time.")
    target = BUILD / f"ChessWar-Setup-v{version()}.exe"
    pictures()
    put_away(target)
    names = {"Version": version(), "Game": GAME, "Licenses": LICENSES, "Pictures": PICTURES, "Target": BUILD, "Name": target.stem,
             "Arguments": f"-- --server={server}" if server else ""}
    subprocess.run([compiler, "/Qp", *(f"/D{k}={v}" for k, v in names.items()), str(SCRIPT)], check=True)
    print(target, target.stat().st_size, "bytes")
    return target


def installed():
    name = re.search(r"AppId=\{(\{[^}]+\})", SCRIPT.read_text(encoding="utf-8"))[1] + "_is1"
    try:
        winreg.CloseKey(winreg.OpenKey(winreg.HKEY_CURRENT_USER, REMOVABLE + "\\" + name))
        return True
    except FileNotFoundError:
        return False


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest()


def shortcuts():
    ask = ("$s = New-Object -ComObject WScript.Shell; foreach ($p in 'Programs', 'Desktop') { $f = Join-Path $s.SpecialFolders($p) 'Chess War.lnk'; "
           "if (Test-Path $f) { $l = $s.CreateShortcut($f); $l.TargetPath + ' ' + $l.Arguments } }")
    told = subprocess.run(["powershell", "-NoProfile", "-Command", ask], capture_output=True, text=True, check=True).stdout
    return [line.strip() for line in told.splitlines() if line.strip()]


def check(setup, server):
    if installed() or shortcuts():
        raise SystemExit("Chess War is installed on this PC. The check would remove it, so it did not run.")
    folder = Path(tempfile.mkdtemp()).resolve() / "Chess War"
    began = time.time()
    subprocess.run([str(setup), *SILENT, f"/DIR={folder}"], check=True)
    took = time.time() - began
    try:
        same = all(digest(folder / f.name) == digest(f) for f in (GAME, LICENSES))
        wanted = f"{folder / 'ChessWar.exe'} {f'-- --server={server}' if server else ''}".strip()
        links = shortcuts()
        fine = {"files are the same": same, "two shortcuts with the right address": links == [wanted] * 2, "Windows can remove it": installed()}
    finally:
        subprocess.run([str(folder / "unins000.exe"), *SILENT], check=True)
    for _ in range(100):
        if not folder.exists():
            break
        time.sleep(0.2)
    fine["nothing is left after removing it"] = not folder.exists() and not shortcuts() and not installed()
    print(f"installed in {took:.0f} seconds")
    for what, well in fine.items():
        print("ok  " if well else "FAIL", what)
    raise SystemExit(0 if all(fine.values()) else 1)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--server", default="", help="address for online play, wss://...; without it the game uses its own")
    args.add_argument("--iscc", default=os.environ.get("ISCC") or shutil.which("iscc") or (str(USUAL) if USUAL.exists() else None))
    args.add_argument("--check", action="store_true", help="install the finished installer, look at everything and remove it")
    args = args.parse_args()
    if args.server and not re.fullmatch(r"wss?://[A-Za-z0-9.-]+(:\d+)?", args.server):
        raise SystemExit("The address has to look like wss://name.of.the.server")
    if args.check:
        check(BUILD / f"ChessWar-Setup-v{version()}.exe", args.server)
    if not args.iscc:
        raise SystemExit("Where is Inno Setup 6? Set ISCC or use --iscc")
    build(args.iscc, args.server)


if __name__ == "__main__":
    main()
