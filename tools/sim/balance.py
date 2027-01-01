import argparse
import json
import math
import os
import re
import shlex
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ABOUT = """Win rates of the eight decks, from thousands of matches between computer players.

fast.cpp plays the matches. It needs a C++ compiler once: put `zig` on the PATH or name one
in the variable CXX, for example CXX="zig c++". The numbers of the game are read from
data/*.json, scripts/piece_config.json and the constants in scripts/core, so a changed
number counts at once; a changed rule has to be changed in fast.cpp as well.

  python tools/sim/balance.py                      all decks, 100 matches per pairing and side
  python tools/sim/balance.py --games 400 --level 2
  python tools/sim/balance.py --set card.infest.cost=2 --set "deck.The Virus.infest=2"
  python tools/sim/balance.py --level 0 --set "easy.The Virus=4"
  python tools/sim/balance.py goal                 all three levels, fails outside 45 to 55 %
  python tools/sim/balance.py check                is fast.cpp still the same game?
"""
ROOT = HERE.parents[1]
BUILD = Path(tempfile.gettempdir()) / "chess-war-sim"
EXE = BUILD / "fast.exe"
FACTIONS = ["Iron Sovereignty", "Eldritch Pact", "Dragon Soul", "Aether-Mech"]
LEVELS = ["Easy", "Normal", "Hard"]
GOAL = (45.0, 55.0)


def build():
    source = HERE / "fast.cpp"
    if EXE.exists() and EXE.stat().st_mtime > source.stat().st_mtime:
        return
    BUILD.mkdir(exist_ok=True)
    compiler = shlex.split(os.environ.get("CXX", "zig c++"))
    subprocess.run([*compiler, "-O3", "-std=c++17", "-march=native", "-DNDEBUG", "-o", str(EXE), str(source)], check=True)


def constants():
    state = (ROOT / "scripts/core/game_state.gd").read_text(encoding="utf-8")
    out = {}
    for name, key in {"ap": "AP_PER_TURN", "first_ap": "FIRST_TURN_AP", "mana_growth_cap": "MANA_GROWTH_CAP", "mana_cap": "MANA_CAP",
                      "hand_limit": "HAND_LIMIT", "draw_turn": "DRAW_TURN", "respawn_turns": "RESPAWN_TURNS",
                      "land_wakes_every": "LAND_WAKES_EVERY", "flock_limit": "FLOCK_LIMIT", "part_hp": "PART_HP"}.items():
        out[name] = int(re.search(rf"const {key} := (\d+)", state)[1])
    tiers = re.search(r"const TIER_AT := \[(\d+), (\d+), (\d+)\]", state)
    out.update(tier1=int(tiers[1]), tier2=int(tiers[2]), tier3=int(tiers[3]))
    return out


def game(changes=()):
    cards = json.loads((ROOT / "data/cards.json").read_text(encoding="utf-8"))
    skills = json.loads((ROOT / "data/skills.json").read_text(encoding="utf-8"))
    pieces = json.loads((ROOT / "scripts/piece_config.json").read_text(encoding="utf-8"))
    numbers = constants()
    noise = {}
    for change in changes:
        path, value = change.rsplit("=", 1)
        kind, *rest = path.split(".")
        if kind == "easy":
            noise[rest[0]] = float(value)
            continue
        value = int(value)
        if kind == "card":
            cards["cards"][rest[0]][rest[1]] = value
        elif kind == "rite":
            cards["rite_cost"][rest[0]] = value
        elif kind == "skill":
            skills[rest[0]][rest[1]] = value
        elif kind == "hero":
            for base in pieces[rest[0]]:
                if rest[1] in ("*", base) and base != "King":
                    pieces[rest[0]][base][rest[2]][rest[3]] = value
        elif kind == "deck":
            for faction in FACTIONS:
                if rest[0] in cards["decks"][faction]:
                    deck = cards["decks"][faction][rest[0]]["cards"]
                    deck[rest[1]] = value
                    if value == 0:
                        del deck[rest[1]]
        elif kind == "number":
            numbers[rest[0]] = value
        else:
            sys.exit("cannot change " + path)
    player = (ROOT / "scripts/core/computer_player.gd").read_text(encoding="utf-8")
    noise = {k: float(v) for k, v in re.findall(r'"([^"]+)": ([\d.]+)', re.search(r"const EASY_NOISE := \{(.*?)\}", player, re.S)[1])} | noise
    lines = [f"number\t{k}\t{v}" for k, v in numbers.items()]
    lines += [f"rite\t{k}\t{int(v)}" for k, v in cards["rite_cost"].items()]
    lines += [f"card\t{k}\t{c['type']}\t{int(c['cost'])}\t{c['target']}\t{c['faction'] or '-'}\t{c.get('role', '-')}\t{int(c.get('reach', 0))}\t{c.get('from', '-')}" for k, c in cards["cards"].items()]
    lines += [f"skill\t{k}\t{int(c['ap'])}\t{int(c['cooldown'])}\t{c['target']}\t{int(c['range'])}\t{int(c['power'])}" for k, c in skills.items()]
    for faction in FACTIONS:
        for base, roles in pieces[faction].items():
            for role, h in roles.items():
                squares = " ".join(f"{int(x)} {int(y)}" for x, y in h.get("occupy", [[0, 0]]))
                lines.append(f"hero\t{faction}\t{base}\t{role}\t{int(h['hp'])}\t{int(h['damage'])}\t{h['move']}\t{h['attack']}\t{h['skill']}\t{squares}")
    names = []
    for faction in FACTIONS:
        for name, deck in cards["decks"][faction].items():
            names.append(name)
            lines.append(f"deck\t{faction}\t{name}\t" + " ".join(c for c, n in deck["cards"].items() for _ in range(int(n))) + f"\t{noise[name]}")
    return "\n".join(lines) + "\n", names


def write(changes=()):
    text, names = game(changes)
    BUILD.mkdir(exist_ok=True)
    handle, path = tempfile.mkstemp(".txt", "config-", BUILD)
    os.close(handle)
    path = Path(path)
    path.write_text(text, encoding="utf-8")
    return path, names


def default_threads():
    return max(1, (os.cpu_count() or 1) // 2)


def play(changes=(), games=100, level=1, seed=1, threads=None, only=-1):
    path, names = write(changes)
    threads = threads or default_threads()
    out = subprocess.run([str(EXE), str(path), "play", str(games), str(seed), str(level), str(threads), str(only)],
                         capture_output=True, text=True, check=True)
    path.unlink()
    if out.stderr:
        print(out.stderr.strip(), file=sys.stderr)
    return [tuple(map(int, line.split())) for line in out.stdout.splitlines()], names


def rates(rows, n=8):
    parts = [[] for _ in range(n)]
    for a, b, won, lost, drawn, _ in rows:
        total = won + lost + drawn
        parts[a].append((won + drawn / 2) / total)
        parts[b].append((lost + drawn / 2) / total)
    return [sum(p) / len(p) if p else math.nan for p in parts]


def outside(rates, names, goal=GOAL):
    low, high = goal
    bad = []
    for name, rate in zip(names, rates):
        if math.isnan(rate):
            bad.append((name, math.nan))
            continue
        percent = round(100 * rate, 1)
        if percent < low or percent > high:
            bad.append((name, percent))
    return bad


def goal(changes=(), games=100, seed=1, threads=None):
    threads = threads or default_threads()
    failed = False
    for level in range(len(LEVELS)):
        rows, names = play(changes, games, level, seed, threads)
        print(LEVELS[level], end=": ")
        report(rows, names)
        bad = outside(rates(rows, len(names)), names)
        if bad:
            failed = True
            for name, percent in bad:
                print(f"OUTSIDE: {name} {percent:.1f} %")
        else:
            print(f"All decks are between {GOAL[0]:.1f} and {GOAL[1]:.1f} %.")
    return 1 if failed else 0


def report(rows, names):
    total = sum(r[2] + r[3] + r[4] for r in rows)
    each = 2 * total / len(names)
    print(f"{total} matches, {sum(r[4] for r in rows)} drawn, {sum(r[5] for r in rows) / total:.0f} turns on average, "
          f"White won {100 * sum(r[2] for r in rows) / total:.1f} %. Chance alone moves a deck by up to {98 / math.sqrt(each):.1f} points.")
    against = [[math.nan] * len(names) for _ in names]
    for i in range(len(names)):
        for j in range(len(names)):
            mine = [((r[2] if r[0] == i else r[3]) + r[4] / 2) / (r[2] + r[3] + r[4]) for r in rows if {r[0], r[1]} == {i, j}]
            if mine and i != j:
                against[i][j] = sum(mine) / len(mine)
    for i, rate in enumerate(rates(rows, len(names))):
        print(f"{names[i]:<28}{100 * rate:5.1f} %   against each: " + " ".join("  -" if math.isnan(x) else f"{100 * x:3.0f}" for x in against[i]))


def replay(godot, think, files):
    for _ in range(2):
        p = subprocess.Popen([godot, "--headless", "--path", str(ROOT), "-s", "tools/sim/check.gd", "--", think, *files],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
        try:
            return p.communicate(timeout=600)[0]
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)] if os.name == "nt" else ["kill", str(p.pid)], capture_output=True)
            p.communicate()
    return ""


def check(godot, wild, thought):
    path, _ = write()
    folder = BUILD / "traces"
    folder.mkdir(exist_ok=True)
    for old in folder.glob("*.tsv"):
        old.unlink()
    jobs = []
    for i in range(wild):
        jobs.append((folder / f"wild{i}.tsv", ["wild", str(i * 5 % 56), str(9000 + i), "450"], "0"))
    for i in range(thought):
        jobs.append((folder / f"match{i}.tsv", ["trace", str(i * 11 % 56), str(500 + i), str(i % 2)], "1"))
    running = []
    for file, args, _ in jobs:
        with open(file, "w", encoding="utf-8", newline="\n") as f:
            running.append(subprocess.Popen([str(EXE), str(path), *args], stdout=f))
    if any(p.wait() for p in running):
        sys.exit("fast.cpp stopped with an error")
    groups = {}
    for i, (file, _, think) in enumerate(jobs):
        groups.setdefault((think, i % 16 if think == "0" else i), []).append(str(file))
    with ThreadPoolExecutor(len(groups)) as pool:
        texts = list(pool.map(lambda g: replay(godot, g[0][0], g[1]), groups.items()))
    bad = same = steps = alike = asked = 0
    for files, text in zip(groups.values(), texts):
        for file in files:
            if not re.search(rf"^(SAME|DIFFERENT) .*{Path(file).name}", text, re.M):
                print(f"NO RESULT for {Path(file).name}")
        for line in text.splitlines():
            if line.startswith("SAME"):
                same += 1
                n = [int(x) for x in re.findall(r" (\d+)", line)]
                steps += n[0]
                if len(n) > 1:
                    alike += n[1]
                    asked += n[0]
            elif re.match(r"DIFFERENT|   (game|fast) |SCRIPT ERROR", line):
                bad += line.startswith(("DIFFERENT", "SCRIPT"))
                print(line[:400])
    path.unlink()
    print(f"{same} of {len(jobs)} matches the same in all {steps} steps; the computer players agreed in {alike} of {asked} decisions")
    return 1 if bad or same != len(jobs) else 0


def main(argv=None):
    p = argparse.ArgumentParser(description=ABOUT, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("what", nargs="?", default="play", choices=["play", "goal", "check"])
    p.add_argument("--games", type=int, default=100, help="matches per pairing and side (56 of these)")
    p.add_argument("--level", type=int, default=1, help="0 Easy, 1 Normal, 2 Hard")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--threads", type=int, default=0)
    p.add_argument("--set", action="append", default=[], help="try a change without touching the files")
    p.add_argument("--godot", default=os.environ.get("GODOT", "godot"))
    p.add_argument("--wild", type=int, default=64, help="check: matches with random actions")
    p.add_argument("--thought", type=int, default=8, help="check: matches in which the real computer player is asked too")
    a = p.parse_args(argv)
    build()
    if a.what == "check":
        return check(a.godot, a.wild, a.thought)
    if a.what == "goal":
        return goal(a.set, a.games, a.seed, a.threads)
    rows, names = play(a.set, a.games, a.level, a.seed, a.threads)
    print(LEVELS[a.level], end=": ")
    report(rows, names)
    return 0


if __name__ == "__main__":
    sys.exit(main())
