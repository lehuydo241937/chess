import argparse
import csv
import io
import json
import re
import shlex
import shutil
import subprocess
import tarfile
import webbrowser
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/matches"
HOME = ROOT / "server/home.txt"
NAME = re.compile(r"[0-9a-f]{32}\.json")
LARGEST = 1 << 22
OVERLAP = 3600
LATEST = 60 * 86400


def fetch(logs):
    if not HOME.exists():
        raise SystemExit(f"{HOME} is missing. It holds one line: the ssh command that reaches the server.")
    newest = max((int(f.stat().st_mtime) for f in logs.glob("*.json")), default=0)
    since = max(newest - OVERLAP, 0)
    ask = f'cd ~/chess-war/matches && find . -name "*.json" -newermt "@{since}" -print0 | tar czf - --null -T -'
    got = subprocess.run([*shlex.split(HOME.read_text(encoding="utf-8")), ask], capture_output=True)
    if got.returncode:
        raise SystemExit(f"The server did not answer: {got.stderr.decode(errors='replace').strip()}")
    count = 0
    with tarfile.open(fileobj=io.BytesIO(got.stdout)) as tar:
        for member in tar:
            name = Path(member.name).name
            if member.isfile() and NAME.fullmatch(name) and member.size <= LARGEST:
                (logs / name).write_bytes(tar.extractfile(member).read())
                count += 1
    print(count, "new or changed logs from the server")


def read(logs):
    matches = []
    for file in sorted(logs.glob("*.json")):
        try:
            match = json.loads(file.read_text(encoding="utf-8"))
            if not 0 <= match["received"] - match["started"] <= LATEST:
                match["started"] = match["received"] - match["seconds"]
            summary(match)
            datetime.fromtimestamp(match["started"])
        except (ValueError, KeyError, TypeError, IndexError, OSError, OverflowError):
            print("cannot be read:", file.name)
            continue
        if match["id"] == file.stem and NAME.fullmatch(file.name):
            matches.append(match)
    return sorted(matches, key=lambda m: m["started"], reverse=True)


def plain(name):
    if name.startswith("__"):
        raise ValueError(name)
    return name


def summary(m):
    used = {"White": {}, "Black": {}}
    for move in m["moves"]:
        name = move.get("card") or move.get("ability")
        if name:
            plain(name)
            used[move["side"]][name] = used[move["side"]].get(name, 0) + 1
    return {
        "id": m["id"], "started": m["started"], "seconds": m["seconds"], "mode": plain(m["mode"]), "level": m["level"], "game": m["game"], "build": m["build"],
        "sides": [{"faction": s["faction"], "deck": plain(s["deck"]), "by": s["by"]} for s in (m["sides"][0], m["sides"][1])],
        "result": {"finished": m["result"]["finished"], "winner": m["result"]["winner"], "how": m["result"]["how"]},
        "turns": m["turns"], "undos": m["undos"], "moves": len(m["moves"]), "used": used,
        "left": [len(m["pieces"]["White"]), len(m["pieces"]["Black"])],
    }


def script(call, value):
    return f"{call}({json.dumps(value, ensure_ascii=True, separators=(',', ':'))});\n"


def safe(value):
    return "'" + value if isinstance(value, str) and value[:1] in ("=", "+", "-", "@", "\t", "\r") else value


def table(file, head, rows):
    with open(file, "w", encoding="utf-8-sig", newline="") as f:
        out = csv.writer(f)
        out.writerow(head)
        out.writerows([safe(v) for v in row] for row in rows)


def write(matches, out):
    pages = out / "match"
    shutil.rmtree(pages, ignore_errors=True)
    pages.mkdir(parents=True)
    for m in matches:
        (pages / f"{m['id']}.js").write_text(script("opened", m), encoding="utf-8")
    made = datetime.now().strftime("%Y-%m-%d %H:%M")
    (out / "data.js").write_text(script("loaded", {"made": made, "matches": [summary(m) for m in matches]}), encoding="utf-8")
    shutil.copyfile(Path(__file__).with_suffix(".html"), out / "index.html")
    when = lambda m: datetime.fromtimestamp(m["started"]).strftime("%Y-%m-%d %H:%M")
    table(out / "matches.csv", ["match", "started", "minutes", "mode", "level", "version", "white faction", "white deck", "white by", "black faction", "black deck", "black by",
                                "finished", "winner", "how", "turns", "moves", "undos", "white pieces left", "black pieces left"],
          [[m["id"], when(m), round(m["seconds"] / 60, 1), m["mode"], m["level"], m["game"], *(s[k] for s in m["sides"][:2] for k in ("faction", "deck", "by")),
            "yes" if m["result"]["finished"] else "no", m["result"]["winner"], m["result"]["how"], m["turns"], len(m["moves"]), m["undos"],
            len(m["pieces"]["White"]), len(m["pieces"]["Black"])] for m in matches])
    table(out / "moves.csv", ["match", "number", "turn", "side", "kind", "piece", "from", "to", "card", "ability", "text", "results"],
          [[m["id"], n, v["turn"], v["side"], v["kind"], *(v.get(k, "") for k in ("piece", "from", "to", "card", "ability", "text")), "; ".join(v["results"])]
           for m in matches for n, v in enumerate(m["moves"], 1)])


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--logs", type=Path, help="read the logs of this folder and leave the server alone")
    args.add_argument("--out", type=Path, default=OUT)
    args.add_argument("--quiet", action="store_true", help="do not open the page")
    args = args.parse_args()
    logs = args.logs or args.out / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    if not args.logs:
        fetch(logs)
    matches = read(logs)
    write(matches, args.out)
    page = args.out.resolve() / "index.html"
    print(len(matches), "matches:", page)
    if not args.quiet:
        webbrowser.open(page.as_uri())


if __name__ == "__main__":
    main()
