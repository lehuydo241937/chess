import argparse
import os
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTE = ROOT / "docs/MANDATORY.md"
AT_ONCE = 6
PATIENCE = 170


def run(godot, name, only):
    words = [godot, "--headless", "--path", str(ROOT), "-s", "tests/run_tests.gd", "--", name, *only]
    try:
        text = subprocess.run(words, capture_output=True, timeout=PATIENCE).stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired:
        text = f"FAIL {name} did not end within {PATIENCE} seconds"
    told = [line for line in text.splitlines() if re.match(r"FAIL|     \S", line)]
    result = re.search(r"passed=(\d+) failed=(\d+)", text)
    passed, failed = map(int, result.groups()) if result else (0, 1)
    if not passed and not failed:
        told.append(f"FAIL {name} ran no test")
        failed = 1
    return passed, failed, told


def main():
    args = argparse.ArgumentParser()
    args.add_argument("which", nargs="?", default="", help="'mandatory', or a part of the name of a test file")
    args.add_argument("--godot", default=os.environ.get("GODOT") or shutil.which("godot"))
    args = args.parse_args()
    if not args.godot:
        raise SystemExit("Where is Godot? Set GODOT or use --godot")
    names = sorted(f.stem for f in (ROOT / "tests").glob("test_*.gd") if f.stem != "test_case")
    only = []
    if args.which == "mandatory":
        names = sorted(set(re.findall(r"`(test_\w+)\.gd`", NOTE.read_text(encoding="utf-8"))))
        only = ["mandatory"]
    else:
        names = [n for n in names if args.which in n]
    with ThreadPoolExecutor(AT_ONCE) as pool:
        results = list(pool.map(lambda n: run(args.godot, n, only), names))
    for _, _, told in results:
        print(*told, sep="\n", end="\n" if told else "")
    failed = sum(r[1] for r in results)
    print(f"{len(names)} files, {sum(r[0] for r in results)} tests passed, {failed} failed")
    raise SystemExit(1 if failed or not names else 0)


if __name__ == "__main__":
    main()
