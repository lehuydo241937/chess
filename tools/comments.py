import argparse
import ast
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NAMES = {
    "Dockerfile": "docker",
    "project.godot": "godot",
    ".gitignore": "git",
    ".gitattributes": "git",
    ".editorconfig": "hash",
}
KINDS = {
    ".gd": "gd",
    ".py": "py",
    ".cpp": "c",
    ".gdshader": "c",
    ".gdshaderinc": "c",
    ".sh": "sh",
    ".yml": "yaml",
    ".yaml": "yaml",
    ".conf": "hash",
    ".toml": "toml",
    ".cfg": "ini",
    ".ini": "ini",
    ".iss": "iss",
    ".css": "css",
    ".js": "js",
    ".mjs": "js",
    ".html": "html",
    ".svg": "html",
}
REGEX_KEYWORDS = {
    "return",
    "case",
    "throw",
    "in",
    "instanceof",
    "typeof",
    "void",
    "delete",
    "new",
    "do",
    "else",
    "of",
    "yield",
    "await",
    "export",
    "default",
}
JS_TYPES = {
    "",
    "module",
    "text/javascript",
    "application/javascript",
    "application/ecmascript",
    "text/ecmascript",
    "text/x-javascript",
    "application/x-javascript",
    "text/jscript",
    "text/livescript",
    "text/javascript1.0",
    "text/javascript1.1",
    "text/javascript1.2",
    "text/javascript1.3",
    "text/javascript1.4",
    "text/javascript1.5",
    "text/x-ecmascript",
    "application/x-ecmascript",
}
MARK = "\0"


def kind_of(path):
    path = Path(path)
    if path.name in NAMES:
        return NAMES[path.name]
    kind = KINDS.get(path.suffix.lower())
    if kind:
        return kind
    if path.suffix == "" and ".githooks" in path.parent.parts:
        return "sh"
    return None


def line_end(text, i):
    pos = text.find("\n", i)
    return len(text) if pos == -1 else pos


def end_of_string(text, i, triple=False, escape=True, doubled=False, multiline=True):
    quote = text[i] * 3 if triple and text[i:i + 3] == text[i] * 3 else text[i]
    i += len(quote)
    while i < len(text):
        if doubled and text.startswith(quote * 2, i):
            i += len(quote) * 2
            continue
        if text.startswith(quote, i):
            return i + len(quote)
        if not multiline and len(quote) == 1 and text[i] == "\n":
            raise ValueError("unclosed string")
        if escape and text[i] == "\\":
            i += 2
            continue
        i += 1
    raise ValueError("unclosed string")


def scan(text, kind):
    found, i = [], 0
    while i < len(text):
        start = i
        if text[i] in "\"'":
            i = end_of_string(text, i, triple=(kind == "gd"))
        elif kind == "c" and text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end == -1:
                raise ValueError("unclosed comment")
            i = end + 2
            found.append((start, i, ""))
        elif text.startswith("//" if kind == "c" else "#", i):
            i = line_end(text, i)
            found.append((start, i, ""))
        else:
            i += 1
    return found


def scan_sh(text):
    found, i = [], 0
    if text.startswith("#!"):
        i = line_end(text, 0)
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
        elif ch == '"':
            i = end_of_string(text, i, escape=True)
        elif ch == "'":
            i = end_of_string(text, i, escape=False)
        elif ch == "#" and (i == 0 or text[i - 1].isspace()):
            end = line_end(text, i)
            found.append((i, end, ""))
            i = end
        else:
            i += 1
    return found


def scan_settings(text, kind):
    found, i, line_start = [], 0, True
    while i < len(text):
        ch = text[i]
        if ch == "\n":
            line_start = True
            i += 1
        elif ch in " \t":
            i += 1
        elif ch == '"':
            i = end_of_string(text, i, triple=(kind == "toml"), escape=True)
            line_start = False
        elif ch == "'" and (kind == "toml" or i == 0 or not text[i - 1].isalnum()):
            i = end_of_string(
                text,
                i,
                triple=(kind == "toml"),
                escape=(kind not in ("yaml", "toml")),
                doubled=(kind == "yaml"),
            )
            line_start = False
        elif ch == "#" and (i == 0 or text[i - 1].isspace()):
            end = line_end(text, i)
            found.append((i, end, ""))
            i = end
            line_start = False
        elif kind == "ini" and ch == ";" and line_start:
            end = line_end(text, i)
            found.append((i, end, ""))
            i = end
            line_start = False
        else:
            line_start = False
            i += 1
    return found


def scan_godot(text):
    found, i, line_start = [], 0, True
    while i < len(text):
        ch = text[i]
        if ch == "\n":
            line_start = True
            i += 1
        elif ch in " \t":
            i += 1
        elif ch == '"':
            i = end_of_string(text, i, escape=True)
            line_start = False
        elif ch == ";" and line_start:
            end = line_end(text, i)
            found.append((i, end, ""))
            i = end
            line_start = False
        else:
            line_start = False
            i += 1
    return found


def scan_css(text):
    found, i = [], 0
    while i < len(text):
        ch = text[i]
        if ch in "\"'":
            i = end_of_string(text, i, escape=True, multiline=False)
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end == -1:
                raise ValueError("unclosed comment")
            found.append((i, end + 2, ""))
            i = end + 2
        else:
            i += 1
    return found


def end_of_regex(text, i):
    i += 1
    in_class = False
    while i < len(text):
        ch = text[i]
        if ch == "\n":
            raise ValueError("unclosed regex")
        if ch == "\\":
            if i + 1 >= len(text) or text[i + 1] == "\n":
                raise ValueError("unclosed regex")
            i += 2
            continue
        if ch == "[":
            in_class = True
        elif ch == "]":
            in_class = False
        elif ch == "/" and not in_class:
            i += 1
            while i < len(text) and text[i].isalpha():
                i += 1
            return i
        i += 1
    raise ValueError("unclosed regex")


def scan_js(text):
    found, i, n = [], 0, len(text)
    can_regex = True
    after_dot = False
    prev_word = ""
    paren_stack = []
    tpl_stack = []
    in_tpl = False
    while i < n:
        if in_tpl:
            ch = text[i]
            if ch == "\\":
                if i + 1 >= n:
                    raise ValueError("unclosed template literal")
                i += 2
            elif text.startswith("${", i):
                tpl_stack.append(0)
                in_tpl = False
                can_regex = True
                after_dot = False
                prev_word = ""
                i += 2
            elif ch == "`":
                in_tpl = False
                can_regex = False
                after_dot = False
                prev_word = ""
                i += 1
            else:
                i += 1
            continue
        ch = text[i]
        if ch.isspace():
            i += 1
        elif text.startswith("//", i):
            end = line_end(text, i)
            found.append((i, end, ""))
            i = end
        elif text.startswith("/*", i):
            end = text.find("*/", i + 2)
            if end == -1:
                raise ValueError("unclosed comment")
            found.append((i, end + 2, ""))
            i = end + 2
        elif ch in "\"'":
            i = end_of_string(text, i, escape=True, multiline=False)
            can_regex = False
            after_dot = False
            prev_word = ""
        elif ch == "`":
            in_tpl = True
            i += 1
        elif ch == "/":
            if can_regex:
                i = end_of_regex(text, i)
                can_regex = False
            else:
                i += 2 if text.startswith("/=", i) else 1
                can_regex = True
            after_dot = False
            prev_word = ""
        elif ch.isalpha() or ch in "_$":
            start = i
            i += 1
            while i < n and (text[i].isalnum() or text[i] in "_$"):
                i += 1
            word = text[start:i]
            if after_dot:
                can_regex = False
                prev_word = ""
            else:
                can_regex = word in REGEX_KEYWORDS
                prev_word = word
            after_dot = False
        elif ch.isdigit() or (ch == "." and i + 1 < n and text[i + 1].isdigit()):
            i += 1
            while i < n and (text[i].isalnum() or text[i] in "._"):
                if text[i] in "eE" and i + 1 < n and text[i + 1] in "+-":
                    i += 2
                else:
                    i += 1
            can_regex = False
            after_dot = False
            prev_word = ""
        elif ch == "(":
            paren_stack.append(prev_word in ("if", "while", "for", "with"))
            can_regex = True
            after_dot = False
            prev_word = ""
            i += 1
        elif ch == ")":
            can_regex = paren_stack.pop() if paren_stack else False
            after_dot = False
            prev_word = ""
            i += 1
        elif ch == "{":
            if tpl_stack:
                tpl_stack[-1] += 1
            can_regex = True
            after_dot = False
            prev_word = ""
            i += 1
        elif ch == "}":
            if tpl_stack and tpl_stack[-1] == 0:
                tpl_stack.pop()
                in_tpl = True
            else:
                if tpl_stack:
                    tpl_stack[-1] -= 1
                can_regex = True
            after_dot = False
            prev_word = ""
            i += 1
        elif ch == "]":
            can_regex = False
            after_dot = False
            prev_word = ""
            i += 1
        elif ch == ".":
            after_dot = not text.startswith("...", i)
            can_regex = True
            prev_word = ""
            i += 3 if text.startswith("...", i) else 1
        elif text.startswith("++", i) or text.startswith("--", i):
            after_dot = False
            prev_word = ""
            i += 2
        else:
            can_regex = True
            after_dot = False
            prev_word = ""
            i += 1
    if in_tpl or tpl_stack:
        raise ValueError("unclosed template literal")
    return found


def script_is_js(attrs_text):
    m = re.search(r"""(?i)(?:^|\s)type\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'=<>`]+))""", attrs_text)
    if not m:
        return True
    raw = next(v for v in m.groups() if v is not None)
    return raw.split(";", 1)[0].strip().lower() in JS_TYPES


def end_of_tag(text, i):
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in "\"'":
            quote = ch
            i += 1
            while i < n and text[i] != quote:
                i += 1
            if i >= n:
                raise ValueError("unclosed attribute string")
            i += 1
        elif ch == ">":
            return i + 1
        else:
            i += 1
    raise ValueError("unclosed tag")


def scan_html(text):
    found, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("<!--", i):
            end = text.find("-->", i + 4)
            if end == -1:
                raise ValueError("unclosed comment")
            found.append((i, end + 3, ""))
            i = end + 3
        elif text.startswith("<![CDATA[", i):
            end = text.find("]]>", i + 9)
            if end == -1:
                raise ValueError("unclosed cdata")
            i = end + 3
        elif text[i] == "<" and i + 1 < n and text[i + 1].isalpha():
            name_start = i + 1
            j = name_start
            while j < n and (text[j].isalnum() or text[j] in "-:"):
                j += 1
            tag = text[name_start:j].lower()
            tag_end = end_of_tag(text, j)
            tag_inner = text[j:tag_end - 1]
            self_closing = tag_inner.rstrip().endswith("/")
            if tag in ("script", "style") and not self_closing:
                close = re.search(r"(?i)</" + tag + r"\s*>", text[tag_end:])
                if not close:
                    raise ValueError("unclosed <%s> tag" % tag)
                body_start = tag_end
                body_end = tag_end + close.start()
                body = text[body_start:body_end]
                if tag == "style":
                    for a, b, instead in scan_css(body):
                        found.append((a + body_start, b + body_start, instead))
                elif script_is_js(tag_inner):
                    for a, b, instead in scan_js(body):
                        found.append((a + body_start, b + body_start, instead))
                i = tag_end + close.end()
            else:
                i = tag_end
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
                    a, b = (
                        (starts[n - 1] + len(lines[n - 1].encode()[:c].decode()))
                        for n, c in [(s.lineno, s.col_offset), (s.end_lineno, s.end_col_offset)]
                    )
                    found.append((a, b, "pass" if len(body) == 1 and not isinstance(node, ast.Module) else ""))
    return sorted(found)


def comments(text, kind):
    if kind == "py":
        return scan_python(text)
    if kind == "docker":
        return [(m.start(), m.end(), "") for m in re.finditer(r"^[ \t]*#.*$", text, re.M)]
    if kind == "git":
        return [(m.start(), m.end(), "") for m in re.finditer(r"^#.*$", text, re.M)]
    if kind == "iss":
        return [(m.start(), m.end(), "") for m in re.finditer(r"^[ \t]*(?:;|//).*$", text, re.M)]
    if kind == "sh":
        return scan_sh(text)
    if kind in ("yaml", "toml", "hash", "ini"):
        return scan_settings(text, kind)
    if kind == "godot":
        return scan_godot(text)
    if kind == "css":
        return scan_css(text)
    if kind == "js":
        return scan_js(text)
    if kind == "html":
        return scan_html(text)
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
    names = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    return [ROOT / n for n in names if kind_of(ROOT / n) and (ROOT / n).exists()]


def label(path, root):
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def main(argv=None):
    p = argparse.ArgumentParser(description="Finds comments in the code; there should be none.")
    p.add_argument("--remove", action="store_true", help="take them out")
    p.add_argument("paths", nargs="*", help="files to check")
    args = p.parse_args(argv)
    targets = [Path(n) for n in args.paths] if args.paths else files()
    total, errors, checked = 0, 0, 0
    for path in targets:
        kind = kind_of(path)
        if not kind:
            continue
        checked += 1
        name = label(path, ROOT)
        try:
            raw = path.read_bytes().decode("utf-8")
            text = raw.replace("\r\n", "\n")
            found = comments(text, kind)
        except (OSError, UnicodeDecodeError, SyntaxError, tokenize.TokenError, ValueError) as err:
            print("%s: %s" % (name, err))
            errors += 1
            continue
        total += len(found)
        for a, _b, _instead in found if not args.remove else []:
            print("%s:%d" % (name, text.count("\n", 0, a) + 1))
        if found and args.remove:
            new = without(text, kind)
            try:
                path.write_bytes((new.replace("\n", "\r\n") if "\r\n" in raw else new).encode("utf-8"))
            except OSError as err:
                print("%s: %s" % (name, err))
                errors += 1
    print("%d comments %s in %d files" % (total, "removed" if args.remove else "found", checked))
    sys.exit(1 if errors or (total and not args.remove) else 0)


if __name__ == "__main__":
    main()
