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
            raise SystemExit(f"{needed} is missing. docs/DEVELOPING.md, \"Building the game\", tells how to make it.")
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


def app_key_name():
    return re.search(r"AppId=\{(\{[^}]+\})", SCRIPT.read_text(encoding="utf-8"))[1] + "_is1"


def read_entry(name):
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REMOVABLE + "\\" + name) as key:
            data = {}
            for field in ("DisplayName", "DisplayVersion", "InstallLocation", "UninstallString"):
                try:
                    data[field] = winreg.QueryValueEx(key, field)[0]
                except FileNotFoundError:
                    pass
            return data
    except FileNotFoundError:
        return None


def chess_war_entries():
    key_name = app_key_name()
    found = []
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REMOVABLE) as root:
            index = 0
            while True:
                try:
                    name = winreg.EnumKey(root, index)
                except OSError:
                    break
                index += 1
                info = read_entry(name)
                if info is not None and (name == key_name or info.get("DisplayName") == "Chess War"):
                    found.append((name, info))
    except FileNotFoundError:
        pass
    return found


def installed():
    return bool(chess_war_entries())


def set_display_version(value):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REMOVABLE + "\\" + app_key_name(), 0, winreg.KEY_SET_VALUE) as key:
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, value)


def delete_entry():
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REMOVABLE + "\\" + app_key_name())
    except FileNotFoundError:
        pass


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hashlib.sha256(f.read()).hexdigest()


def shortcut_paths():
    ask = "$s = New-Object -ComObject WScript.Shell; foreach ($p in 'Programs', 'Desktop') { $p + '|' + (Join-Path $s.SpecialFolders($p) 'Chess War.lnk') }"
    told = subprocess.run(["powershell", "-NoProfile", "-Command", ask], capture_output=True, text=True, check=True).stdout
    return {k: Path(v.strip()) for k, v in (line.split("|", 1) for line in told.splitlines() if "|" in line)}


def shortcuts():
    ask = ("$s = New-Object -ComObject WScript.Shell; foreach ($p in 'Programs', 'Desktop') { $f = Join-Path $s.SpecialFolders($p) 'Chess War.lnk'; "
           "if (Test-Path $f) { $l = $s.CreateShortcut($f); $p + '|' + ($l.TargetPath + ' ' + $l.Arguments).Trim() } }")
    told = subprocess.run(["powershell", "-NoProfile", "-Command", ask], capture_output=True, text=True, check=True).stdout
    return {k: v.strip() for k, v in (line.split("|", 1) for line in told.splitlines() if "|" in line)}


def saves_dir():
    name = re.search(r'config/name="([^"]+)"', (ROOT / "project.godot").read_text(encoding="utf-8"))[1]
    return Path(os.environ["APPDATA"]) / "Godot/app_userdata" / name


def snapshot(folder):
    if not folder.exists():
        return None
    return {path.relative_to(folder).as_posix(): digest(path) for path in sorted(folder.rglob("*")) if path.is_file()}


def read_log(path):
    if not path.exists():
        return ""
    raw = path.read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return raw.decode("utf-16", errors="replace")
    return raw.decode("utf-8-sig", errors="replace")


def run_setup(exe, log_path, folder=None):
    command = [str(exe), *SILENT, f"/LOG={log_path}"]
    if folder is not None:
        command.append(f"/DIR={folder}")
    return subprocess.run(command)


def files_match(folder, expected):
    return all((folder / name).is_file() and digest(folder / name) == sha for name, sha in expected.items())


def wanted_target(folder, server):
    return f"{folder / 'ChessWar.exe'} {f'-- --server={server}' if server else ''}".strip()


def has_single_entry(expected_version, expected_folder=None):
    entries = chess_war_entries()
    if len(entries) != 1 or entries[0][0] != app_key_name():
        return False
    info = entries[0][1]
    if info.get("DisplayVersion") != expected_version:
        return False
    if expected_folder is not None:
        location = info.get("InstallLocation", "").strip()
        if not location or Path(location).resolve() != Path(expected_folder).resolve():
            return False
    return True


def uninstall_current(folder=None):
    location = folder
    if location is None:
        entry = read_entry(app_key_name())
        if entry and entry.get("InstallLocation"):
            location = Path(entry["InstallLocation"].strip())
    if location is not None:
        uninstaller = Path(location) / "unins000.exe"
        if uninstaller.is_file():
            subprocess.run([str(uninstaller), *SILENT], check=False)
            for _ in range(100):
                if not Path(location).exists() and not installed():
                    break
                time.sleep(0.2)


def force_clean(work, links_paths):
    uninstall_current()
    if installed():
        delete_entry()
    for path in links_paths.values():
        if path.exists():
            try:
                path.unlink()
            except OSError:
                pass
    for _ in range(20):
        shutil.rmtree(work, ignore_errors=True)
        if not work.exists():
            break
        time.sleep(0.2)


def check(setup, server, older=None):
    if installed() or shortcuts():
        raise SystemExit("Chess War is installed on this PC. The check would remove it, so it did not run.")
    for needed in (setup, GAME, LICENSES):
        if not needed.exists():
            raise SystemExit(f"{needed} is missing.")
    if older is not None and not older.exists():
        raise SystemExit(f"{older} is missing.")

    ver = version()
    expected = {path.name: digest(path) for path in (GAME, LICENSES)}
    links_paths = shortcut_paths()
    saves = saves_dir()
    saves_before = snapshot(saves)
    work = Path(tempfile.mkdtemp(prefix="chesswar-check-")).resolve()
    logs = work / "logs"
    logs.mkdir()
    results = []
    took = None

    def record(name, problems):
        ok = not problems
        text = name if ok else f"{name}: {', '.join(problems)}"
        results.append((ok, text))
        print("ok  " if ok else "FAIL", text)

    try:
        folder_a = work / "new_pc/Chess War"
        log_a = logs / "new.log"
        began = time.time()
        res = run_setup(setup, log_a, folder_a)
        took = time.time() - began
        problems = []
        if res.returncode != 0:
            problems.append(f"exit code {res.returncode}")
        if not files_match(folder_a, expected):
            problems.append("files do not match")
        wanted_a = wanted_target(folder_a, server)
        if shortcuts() != {"Programs": wanted_a, "Desktop": wanted_a}:
            problems.append("shortcuts are wrong")
        if not has_single_entry(ver, folder_a):
            problems.append("Windows entry is wrong")
        if "Chess War: new" not in read_log(log_a):
            problems.append("log misses Chess War: new")
        record("new PC", problems)

        lic = folder_a / "LICENSES.txt"
        log_c = logs / "repair.log"
        problems = []
        if lic.is_file():
            data = bytearray(lic.read_bytes())
            if data:
                data[0] ^= 1
            else:
                data.append(65)
            lic.write_bytes(data)
            res = run_setup(setup, log_c)
            if res.returncode != 0:
                problems.append(f"exit code {res.returncode}")
            if digest(lic) != expected["LICENSES.txt"]:
                problems.append("LICENSES.txt was not restored")
            if "Chess War: repair" not in read_log(log_c):
                problems.append("log misses Chess War: repair")
        else:
            problems.append("LICENSES.txt missing before repair")
        record("same version", problems)

        game_file = folder_a / "ChessWar.exe"
        log_d = logs / "newer.log"
        problems = []
        if game_file.is_file() and read_entry(app_key_name()) is not None:
            shifted = game_file.stat().st_mtime - 3600
            os.utime(game_file, (shifted, shifted))
            before_mtime = game_file.stat().st_mtime_ns
            set_display_version("99.0.0")
            res = run_setup(setup, log_d)
            if res.returncode == 0:
                problems.append("exit code was 0")
            if game_file.stat().st_mtime_ns != before_mtime:
                problems.append("ChessWar.exe time of change changed")
            if "Chess War: newer 99.0.0 found" not in read_log(log_d):
                problems.append("log misses Chess War: newer 99.0.0 found")
        else:
            problems.append("game or registry entry missing before check")
        record("newer version", problems)

        folder_e = work / "folder_gone/Chess War"
        log_e = logs / "gone.log"
        problems = []
        if folder_a.exists():
            shutil.rmtree(folder_a)
        if read_entry(app_key_name()) is None:
            problems.append("registry entry missing before check")
        else:
            res = run_setup(setup, log_e, folder_e)
            if res.returncode != 0:
                problems.append(f"exit code {res.returncode}")
            if folder_a.exists():
                problems.append("old folder came back")
            if not files_match(folder_e, expected):
                problems.append("files do not match in new folder")
            wanted_e = wanted_target(folder_e, server)
            if shortcuts() != {"Programs": wanted_e, "Desktop": wanted_e}:
                problems.append("shortcuts are wrong")
            if not has_single_entry(ver, folder_e):
                problems.append("Windows entry is wrong")
            if "Chess War: new" not in read_log(log_e):
                problems.append("log misses Chess War: new")
        record("folder gone", problems)

        uninstall_current(folder_e)
        clean_problems = []
        if folder_e.exists():
            clean_problems.append("folder left after uninstall")
        if shortcuts():
            clean_problems.append("shortcuts left after uninstall")
        if installed():
            clean_problems.append("registry entry left after uninstall")
        if clean_problems:
            if installed():
                delete_entry()
            for path in links_paths.values():
                if path.exists():
                    path.unlink()

        if older is not None:
            folder_b1 = work / "update_keep/Chess War"
            other_b1 = work / "update_keep_other/Chess War"
            problems = []
            res_old = run_setup(older, logs / "update_old.log", folder_b1)
            entry_old = read_entry(app_key_name())
            old_ver = entry_old.get("DisplayVersion", "") if entry_old else ""
            if res_old.returncode != 0 or not old_ver:
                problems.append("older installer failed")
            else:
                res_new = run_setup(setup, logs / "update_new.log", other_b1)
                if res_new.returncode != 0:
                    problems.append(f"exit code {res_new.returncode}")
                if not files_match(folder_b1, expected):
                    problems.append("files in first folder do not match")
                if other_b1.exists():
                    problems.append("other /DIR= folder was created")
                if not has_single_entry(ver, folder_b1):
                    problems.append("Windows entry is wrong")
                wanted_b1 = wanted_target(folder_b1, server)
                if shortcuts() != {"Programs": wanted_b1, "Desktop": wanted_b1}:
                    problems.append("shortcuts are wrong")
                if f"Chess War: update from {old_ver}" not in read_log(logs / "update_new.log"):
                    problems.append(f"log misses Chess War: update from {old_ver}")
            record("update", problems)
            uninstall_current(folder_b1)
            if installed():
                delete_entry()
            for path in links_paths.values():
                if path.exists():
                    path.unlink()

            folder_b2 = work / "update_no_desktop/Chess War"
            other_b2 = work / "update_no_desktop_other/Chess War"
            problems = []
            res_old = run_setup(older, logs / "update_old_no_desktop.log", folder_b2)
            entry_old = read_entry(app_key_name())
            old_ver = entry_old.get("DisplayVersion", "") if entry_old else ""
            if res_old.returncode != 0 or not old_ver:
                problems.append("older installer failed")
            else:
                desktop_link = links_paths["Desktop"]
                if desktop_link.exists():
                    desktop_link.unlink()
                res_new = run_setup(setup, logs / "update_new_no_desktop.log", other_b2)
                if res_new.returncode != 0:
                    problems.append(f"exit code {res_new.returncode}")
                if not files_match(folder_b2, expected):
                    problems.append("files in first folder do not match")
                if other_b2.exists():
                    problems.append("other /DIR= folder was created")
                if not has_single_entry(ver, folder_b2):
                    problems.append("Windows entry is wrong")
                links = shortcuts()
                wanted_b2 = wanted_target(folder_b2, server)
                if "Desktop" in links:
                    problems.append("desktop shortcut came back")
                if links.get("Programs") != wanted_b2:
                    problems.append("start menu shortcut is wrong")
                if f"Chess War: update from {old_ver}" not in read_log(logs / "update_new_no_desktop.log"):
                    problems.append(f"log misses Chess War: update from {old_ver}")
            record("update without desktop shortcut", problems)
            uninstall_current(folder_b2)
            if folder_b2.exists():
                clean_problems.append("updated folder left after uninstall")
            if shortcuts():
                clean_problems.append("shortcuts left after update uninstall")
            if installed():
                clean_problems.append("registry entry left after update uninstall")

        record("nothing is left after removing it", clean_problems)

        saves_after = snapshot(saves)
        saves_problems = [] if saves_after == saves_before else ["saves folder changed"]
        record("saves untouched", saves_problems)
    finally:
        force_clean(work, links_paths)

    if took is not None:
        print(f"installed in {took:.0f} seconds")
    raise SystemExit(0 if all(ok for ok, _ in results) else 1)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--server", default="", help="address for online play, wss://...; without it the game uses its own")
    args.add_argument("--iscc", default=os.environ.get("ISCC") or shutil.which("iscc") or (str(USUAL) if USUAL.exists() else None))
    args.add_argument("--check", action="store_true", help="install the finished installer, look at everything and remove it")
    args.add_argument("--older", type=Path, help="earlier installer to test updates, for --check only")
    args = args.parse_args()
    if args.older and not args.check:
        raise SystemExit("--older can only be used with --check")
    if args.server and not re.fullmatch(r"wss?://[A-Za-z0-9.-]+(:\d+)?", args.server):
        raise SystemExit("The address has to look like wss://name.of.the.server")
    if args.check:
        check(BUILD / f"ChessWar-Setup-v{version()}.exe", args.server, args.older)
    if not args.iscc:
        raise SystemExit("Where is Inno Setup 6? Set ISCC or use --iscc")
    build(args.iscc, args.server)


if __name__ == "__main__":
    main()
