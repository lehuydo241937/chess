import argparse
import ast
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KINDS = {".gd": "gd", ".py": "py", ".cpp": "c", ".gdshader": "c", ".gdshaderinc": "c", ".sh": "sh"}
MARK = "\0"


def kind_of(path):
    return "docker" if path.name == "Dockerfile" else KINDS.get(path.suffix)


def end_of_string(text, i, triple):
    quote = text[i] * 3 if triple and text[i:i + 3] == text[i] * 3 else text[i]
    i += len(quote)
    while i < len(text) and not text.startswith(quote, i):
        i += 2 if text[i] == "\\" else 1
    return i + len(quote)


def scan(text, kind):
    found, i = [], 0
    while i < len(text):
        start = i
        if text[i] in "\"'":
            i = end_of_string(text, i, kind == "gd")
        elif kind == "c" and text.startswith("/*", i):
            i = text.index("*/", i) + 2
            found.append((start, i, ""))
        elif text.startswith("//" if kind == "c" else "#", i) and (kind != "sh" or i > 0 and text[i - 1].isspace()):
            i = text.find("\n", i) if "\n" in text[i:] else len(text)
            found.append((start, i, ""))
        else:
            i += 1
    return found


def scan_python(text):
    starts = [0]
    for line in text.splitlines(keepends=True):
        starts.append(starts[-1] + len(line))
    found = []
    for t in tokenize.generate_tokens(io.StringIO(text).readline):
        if t.type == tokenize.COMMENT and not (t.start == (1, 0) and t.string.startswith("#!")):
            found.append((starts[t.start[0] - 1] + t.start[1], starts[t.end[0] - 1] + t.end[1], ""))
    lines = text.splitlines(keepends=True)
    for node in ast.walk(ast.parse(text)):
        for body in [getattr(node, "body", None), getattr(node, "orelse", None)]:
            for s in body if isinstance(body, list) else []:
                if isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant) and isinstance(s.value.value, str):
                    a, b = ((starts[n - 1] + len(lines[n - 1].encode()[:c].decode())) for n, c in [(s.lineno, s.col_offset), (s.end_lineno, s.end_col_offset)])
                    found.append((a, b, "pass" if len(body) == 1 and not isinstance(node, ast.Module) else ""))
    return sorted(found)


def comments(text, kind):
    if kind == "py":
        return scan_python(text)
    if kind == "docker":
        return [(m.start(), m.end(), "") for m in re.finditer(r"^[ \t]*#.*$", text, re.M)]
    return scan(text, kind)


def without(text, kind):
    out, last = [], 0
    for a, b, instead in comments(text, kind):
        out += [text[last:a], instead or MARK + (MARK + "\n") * text.count("\n", a, b) + MARK]
        last = b
    lines, gap, cut = [], [0], False
    for line in "".join([*out, text[last:]]).split("\n"):
        code = re.sub(r"\s*\0+\s*$", "", line) if MARK in line else line
        code = re.sub(r"\s*\0+\s*", " ", code)
        if code.strip() == "":
            if MARK in line:
                cut = True
                gap.append(0)
            else:
                gap[-1] += 1
            continue
        blank = max(gap) if cut else gap[-1]
        if cut and (not lines or gap[0] == 0 and lines[-1].rstrip().endswith((":", "{", "[", "("))):
            blank = 0
        lines += [""] * blank + [code]
        gap, cut = [0], False
    return "\n".join(lines) + "\n"


def files():
    names = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    return [ROOT / n for n in names if kind_of(ROOT / n) and (ROOT / n).exists()]


def main():
    p = argparse.ArgumentParser(description="Finds comments in the code; there should be none.")
    p.add_argument("--remove", action="store_true", help="take them out")
    args = p.parse_args()
    total = 0
    for path in files():
        raw = path.read_bytes().decode("utf-8")
        text = raw.replace("\r\n", "\n")
        found = comments(text, kind_of(path))
        total += len(found)
        for a, _b, _instead in found if not args.remove else []:
            print("%s:%d" % (path.relative_to(ROOT).as_posix(), text.count("\n", 0, a) + 1))
        if found and args.remove:
            new = without(text, kind_of(path))
            path.write_bytes((new.replace("\n", "\r\n") if "\r\n" in raw else new).encode("utf-8"))
    print("%d comments %s" % (total, "removed" if args.remove else "found"))
    sys.exit(1 if total and not args.remove else 0)


if __name__ == "__main__":
    main()
