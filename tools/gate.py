import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent


def main():
    godot = os.environ.get("GODOT") or shutil.which("godot")
    if not godot:
        print("Godot not found: set GODOT or put godot in PATH", flush=True)
        raise SystemExit(1)

    steps = [
        ("comments", [sys.executable, str(ROOT / "tools" / "comments.py")]),
        ("cards", [sys.executable, str(ROOT / "tools" / "cards.py")]),
        ("python tests", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", "test_*.py"]),
        ("godot tests", [sys.executable, str(ROOT / "tools" / "tests.py")]),
    ]

    for name, command in steps:
        print(f"==> {name}", flush=True)
        result = subprocess.run(command, cwd=ROOT)
        if result.returncode != 0:
            print(f"Gate failed at step: {name}", flush=True)
            raise SystemExit(1)

    print("All gate steps passed", flush=True)
    raise SystemExit(0)


if __name__ == "__main__":
    main()
