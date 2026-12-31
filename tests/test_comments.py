import contextlib
import importlib.util
import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOL_PATH = Path(__file__).resolve().parent.parent / "tools" / "comments.py"


def load_module():
    spec = importlib.util.spec_from_file_location("comments_checker", TOOL_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MOD = load_module()


def line_numbers(text, path_str):
    kind = MOD.kind_of(Path(path_str))
    return [text.count("\n", 0, a) + 1 for a, _b, _instead in MOD.comments(text, kind)]


def run_cli(args, cwd=None):
    return subprocess.run(
        [sys.executable, str(TOOL_PATH), *args],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


class TestKinds(unittest.TestCase):
    def test_existing_and_new_kinds_are_recognized(self):
        expected = [
            "a.gd", "a.py", "a.cpp", "a.gdshader", "a.gdshaderinc", "a.sh", "Dockerfile",
            "a.yml", "a.yaml", "a.conf", "a.toml", "a.cfg", "a.ini",
            ".gitignore", ".gitattributes", ".editorconfig",
            "project.godot", "server/project.godot", "tools/installer.iss",
            "a.css", "a.js", "a.mjs", "a.html", "a.svg",
            ".githooks/pre-push",
        ]
        for name in expected:
            with self.subTest(name=name):
                self.assertIsNotNone(MOD.kind_of(Path(name)))

    def test_godot_generated_files_are_ignored(self):
        for name in ["scenes/world.tscn", "scr/theme.tres", "scr/a.png.import", "scripts/ui.gd.uid"]:
            with self.subTest(name=name):
                self.assertIsNone(MOD.kind_of(Path(name)))

    def test_githooks_with_suffix_keeps_its_own_kind(self):
        self.assertEqual(MOD.kind_of(Path(".githooks/pre-push")), MOD.kind_of(Path("run.sh")))
        self.assertEqual(MOD.kind_of(Path(".githooks/check.py")), "py")


class TestHashAndIniSettings(unittest.TestCase):
    def test_yaml_comments_and_lookalikes(self):
        text = "\n".join([
            "# top comment",
            'color: "#fff"',
            "accent: '#000'",
            "title: Player's guide",
            "key: value # inline comment",
            "anchor: page#top",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "config.yml"), [1, 5])
        self.assertEqual(line_numbers(text, "config.yaml"), [1, 5])

    def test_conf_toml_editorconfig_comments_and_lookalikes(self):
        for name in ["nginx.conf", "pyproject.toml", ".editorconfig"]:
            text = "\n".join([
                "# leading comment",
                'quoted = "has # inside"',
                "single = 'also # inside'",
                "plain = item#1",
                "setting = 1 # trailing comment",
            ]) + "\n"
            with self.subTest(name=name):
                self.assertEqual(line_numbers(text, name), [1, 5])

    def test_cfg_and_ini_support_hash_and_leading_semicolon(self):
        for name in ["export_presets.cfg", "app.ini"]:
            text = "\n".join([
                "# hash comment",
                "; semicolon comment",
                "  ; indented semicolon comment",
                'path = "a;b # not comment"',
                "list = one;two",
                "flag = true # inline hash",
            ]) + "\n"
            with self.subTest(name=name):
                self.assertEqual(line_numbers(text, name), [1, 2, 3, 6])

    def test_gitignore_and_gitattributes_only_at_line_start(self):
        for name in [".gitignore", ".gitattributes"]:
            text = "\n".join([
                "# whole line comment",
                "build/ # not a comment",
                "\\#literal",
                "*.tmp",
                "# second comment",
            ]) + "\n"
            with self.subTest(name=name):
                self.assertEqual(line_numbers(text, name), [1, 5])


class TestGodotAndIss(unittest.TestCase):
    def test_project_godot_comments_and_multiline_strings(self):
        text = "\n".join([
            "; header comment",
            "   ; indented comment",
            'config/name="Chess;War"',
            'config/notes="first line',
            "; not a comment inside string",
            'third line"',
            "key=a;b",
            "; trailing comment",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "project.godot"), [1, 2, 8])

    def test_iss_semicolon_and_double_slash_at_line_start(self):
        text = "\n".join([
            "; top comment",
            "  ; indented semicolon",
            "// slash comment",
            "  // indented slash",
            'Name: desktop; Description: "Put on desktop"',
            "AppVersion={#Version}",
            "AppURL=https://example.com/game",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "tools/installer.iss"), [1, 2, 3, 4])


class TestCssAndJavaScript(unittest.TestCase):
    def test_css_comments_and_string_lookalikes(self):
        text = "\n".join([
            "/* block comment */",
            'a::before { content: "/* not a comment */"; }',
            "b::after { content: '/* also not */'; }",
            "body { background: url(https://example.com/bg.png); }",
            "p { color: red; /* inline",
            "multiline */ }",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "style.css"), [1, 5])

    def test_js_and_mjs_comments_and_lookalikes(self):
        text = "\n".join([
            "// line comment",
            'const url = "https://example.com/a//b";',
            "const single = '/* not */';",
            "const re1 = /https?:\\/\\//;",
            "const re2 = /a[//]b[/*]c/g;",
            "const tpl = `http://x /* y */ ${1 + /* inside tpl */ 2}`;",
            "const ratio = a / b; // after division",
            "const half = (a + b) / 2; /* block after div */",
            "if (ok) /foo[//]bar/.test(url);",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "app.js"), [1, 6, 7, 8])
        self.assertEqual(line_numbers(text, "app.mjs"), [1, 6, 7, 8])


class TestHtmlAndSvg(unittest.TestCase):
    def test_html_comments_script_style_and_line_numbers(self):
        text = "\n".join([
            "<!DOCTYPE html>",
            "<html>",
            "<head>",
            "<!-- html comment -->",
            "<style>",
            'a { content: "/* not */"; }',
            "/* css comment on line 7 */",
            "</style>",
            "</head>",
            "<body>",
            '<p data-x="<!-- attr not comment -->">ok</p>',
            "<script>",
            'const u = "https://example.com";',
            "const r = /[//]/;",
            "// js comment on line 15",
            "</script>",
            '<script type="application/json">',
            '{"note": "// ignored non-js script"}',
            "// still ignored because type is json",
            "</script>",
            '<script type="module">',
            "/* module comment on line 22 */",
            "</script>",
            "</body>",
            "</html>",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "page.html"), [4, 7, 15, 22])

    def test_svg_comments_and_embedded_blocks(self):
        text = "\n".join([
            '<svg xmlns="http://www.w3.org/2000/svg">',
            "<!-- svg comment -->",
            "<style>",
            "/* svg style comment */",
            'text { content: "/* keep */"; }',
            "</style>",
            "<script>",
            "// svg script comment",
            "</script>",
            "</svg>",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "icon.svg"), [2, 4, 8])


class TestShellAndShebang(unittest.TestCase):
    def test_shell_and_githook_shebang_allowed_comments_found(self):
        text = "\n".join([
            "#!/bin/sh",
            "set -e",
            "# real comment",
            'echo "# inside quotes"',
            "echo ${#HOME} foo#bar",
            "echo ok # trailing comment",
        ]) + "\n"
        self.assertEqual(line_numbers(text, "run.sh"), [3, 6])
        self.assertEqual(line_numbers(text, ".githooks/pre-push"), [3, 6])

    def test_shell_line_one_comment_without_shebang_is_found(self):
        text = "# not a shebang\necho hi\n"
        self.assertEqual(line_numbers(text, "run.sh"), [1])
        self.assertEqual(line_numbers(text, ".githooks/pre-commit"), [1])

    def test_python_shebang_allowed_but_comment_found(self):
        text = "#!/usr/bin/env python3\nx = 1\n# real\n"
        self.assertEqual(line_numbers(text, "tool.py"), [3])


class TestRemoveAndErrors(unittest.TestCase):
    def test_remove_on_every_new_kind(self):
        samples = [
            ("a.yml", '# top\ncolor: "#fff"\nkey: 1 # inline\n', 'color: "#fff"\nkey: 1\n'),
            ("a.conf", '# top\nval "a # b";\nport 80; # inline\n', 'val "a # b";\nport 80;\n'),
            ("a.toml", '# top\nx = "a # b"\ny = 2 # inline\n', 'x = "a # b"\ny = 2\n'),
            ("a.cfg", "; top\n# second\nk = 1 # inline\n", "k = 1\n"),
            ("a.ini", "  ; top\nk = a;b\n", "k = a;b\n"),
            (".gitignore", "# top\nbuild/ # keep\n", "build/ # keep\n"),
            (".gitattributes", "# top\n* text=auto\n", "* text=auto\n"),
            (".editorconfig", "# top\nroot = true # inline\n", "root = true\n"),
            (
                "project.godot",
                '; top\nconfig/notes="a\n; inside\nb"\n',
                'config/notes="a\n; inside\nb"\n',
            ),
            ("setup.iss", "; top\n// second\nName: a; Value: b\n", "Name: a; Value: b\n"),
            ("a.css", '/* top */\na { content: "/* keep */"; }\n', 'a { content: "/* keep */"; }\n'),
            ("a.js", '// top\nconst u = "https://x";\nconst r = /[//]/;\n', 'const u = "https://x";\nconst r = /[//]/;\n'),
            ("a.mjs", "/* top */\nexport const x = 1; // end\n", "export const x = 1;\n"),
            (
                "a.html",
                "<!-- top -->\n<style>\n/* css */\nbody{}\n</style>\n<script>\n// js\nconst x = 1;\n</script>\n",
                "<style>\nbody{}\n</style>\n<script>\nconst x = 1;\n</script>\n",
            ),
            ("a.svg", "<svg>\n<!-- c -->\n<rect/>\n</svg>\n", "<svg>\n<rect/>\n</svg>\n"),
            (".githooks/pre-push", "#!/bin/sh\n# remove me\necho ok\n", "#!/bin/sh\necho ok\n"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            paths = []
            for rel, before, _after in samples:
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(before, encoding="utf-8")
                paths.append(target)
            res = run_cli(["--remove", *[str(p) for p in paths]], cwd=tmp)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn(f"in {len(paths)} files", res.stdout.strip().splitlines()[-1])
            for rel, _before, expected_after in samples:
                target = root / rel
                with self.subTest(rel=rel):
                    self.assertEqual(target.read_text(encoding="utf-8"), expected_after)
            check = run_cli([str(p) for p in paths], cwd=tmp)
            self.assertEqual(check.returncode, 0, check.stdout + check.stderr)
            self.assertEqual(
                check.stdout.strip().splitlines()[-1],
                f"0 comments found in {len(paths)} files",
            )

    def test_unreadable_utf8_file_is_printed_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "broken.yml"
            bad.write_bytes(b"\xff\xfe\x80\x81")
            res = run_cli([str(bad)], cwd=tmp)
            self.assertEqual(res.returncode, 1)
            self.assertIn("broken.yml", res.stdout + res.stderr)

    def test_os_error_unreadable_file_is_printed_and_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "secret.yml"
            target.write_text("a: 1\n", encoding="utf-8")
            buf = io.StringIO()
            with mock.patch.object(Path, "read_bytes", side_effect=PermissionError("denied")):
                with contextlib.redirect_stdout(buf):
                    with self.assertRaises(SystemExit) as exited:
                        MOD.main([str(target)])
            self.assertEqual(exited.exception.code, 1)
            self.assertIn("secret.yml", buf.getvalue())

    def test_unparseable_files_are_printed_and_fail(self):
        cases = [
            ("bad.py", "def broken(:\n"),
            ("bad.css", "body { /* unclosed\n"),
            ("bad.js", "const x = 1; /* unclosed\n"),
            ("bad.html", "<div><!-- unclosed\n"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            for name, content in cases:
                target = Path(tmp) / name
                target.write_text(content, encoding="utf-8")
                with self.subTest(name=name):
                    res = run_cli([str(target)], cwd=tmp)
                    self.assertEqual(res.returncode, 1)
                    self.assertIn(name, res.stdout + res.stderr)

    def test_works_from_another_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            other = Path(tmp)
            sample = other / "clean.yaml"
            sample.write_text('color: "#fff"\n', encoding="utf-8")
            res = run_cli([str(sample)], cwd=str(other))
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertEqual(res.stdout.strip().splitlines()[-1], "0 comments found in 1 files")


if __name__ == "__main__":
    unittest.main()
