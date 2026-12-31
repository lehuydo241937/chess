import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CARDS_PATH = ROOT / "tools" / "cards.py"


def load_cards():
    spec = importlib.util.spec_from_file_location("cards", CARDS_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["cards"] = module
    spec.loader.exec_module(module)
    return module


VALID_YELLOW = """# Yellow cards

```
## B999: Template example

- Times seen: 99
- Status: bogus
```

# List

## B001: Fixed yellow mistake

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
- Cause: something broke
- Repair: fixed it
- Tests: `test_example.gd` `test_one`

## B002: Open yellow mistake

- Times seen: 1
- Dates: 2026-12-31
- Status: open
- Cause: still open
"""

VALID_RED = """# Red cards

```
## B999: Template red example

- Times seen: 1
- Status: broken
```

# List

## B003: Repeated mistake

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: fixed
- Cause: happened twice
- Repair: fixed properly
- Tests: `test_example.gd` `test_three`
- Check: `python -c "import sys; sys.exit(0)"`
"""


class TestCards(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cards = load_cards()

    def test_valid_lists_have_no_errors(self):
        errors = self.cards.check_lists(VALID_YELLOW, VALID_RED)
        self.assertEqual(errors, [])

    def test_real_lists_have_no_errors(self):
        yellow = (ROOT / "quality" / "yellow-card.md").read_text(encoding="utf-8")
        red = (ROOT / "quality" / "red-card.md").read_text(encoding="utf-8")
        errors = self.cards.check_lists(yellow, red)
        self.assertEqual(errors, [])

    def test_lf_and_crlf(self):
        yellow_crlf = VALID_YELLOW.replace("\n", "\r\n")
        red_crlf = VALID_RED.replace("\n", "\r\n")
        lf_cards, lf_errors = self.cards.parse_cards(VALID_YELLOW, "yellow-card.md")
        crlf_cards, crlf_errors = self.cards.parse_cards(yellow_crlf, "yellow-card.md")
        self.assertEqual(lf_errors, [])
        self.assertEqual(crlf_errors, [])
        self.assertEqual(lf_cards, crlf_cards)
        self.assertEqual(len(crlf_cards), 2)
        self.assertEqual(self.cards.check_lists(yellow_crlf, red_crlf), [])

    def test_code_fences_are_left_out(self):
        text = """# Yellow cards

```
## B001: Ignored template
##BadHeading
### Another bad heading
- Times seen: 99
```

# List

## B001: Real card

- Times seen: 1
- Dates: 2026-12-30
- Status: open
"""
        parsed, errors = self.cards.parse_cards(text, "yellow-card.md")
        self.assertEqual(errors, [])
        self.assertEqual(len(parsed), 1)
        self.assertEqual(parsed[0].number, "B001")
        self.assertEqual(parsed[0].title, "Real card")
        self.assertEqual(self.cards.check_lists(text, VALID_RED), [])

    def test_yellow_card_not_seen_once(self):
        for value in ["0", "2", "one", ""]:
            yellow = f"""# Yellow cards

# List

## B010: Bad count

- Times seen: {value}
- Dates: 2026-12-30
- Status: open
"""
            errors = self.cards.check_lists(yellow, VALID_RED, "yellow.md", "red.md")
            self.assertTrue(errors, f"expected error for Times seen: {value!r}")
            self.assertTrue(any("yellow.md" in e and "B010" in e for e in errors), errors)

        missing_times = """# Yellow cards

# List

## B010: Missing count

- Dates: 2026-12-30
- Status: open
"""
        errors = self.cards.check_lists(missing_times, VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e and "B010" in e for e in errors), errors)

    def test_red_card_seen_fewer_than_two_or_without_number(self):
        for value in ["0", "1", "two", ""]:
            red = f"""# Red cards

# List

## B020: Bad red count

- Times seen: {value}
- Dates: 2026-12-30
- Status: open
- Check: `echo ok`
"""
            errors = self.cards.check_lists(VALID_YELLOW, red, "yellow.md", "red.md")
            self.assertTrue(errors, f"expected error for Times seen: {value!r}")
            self.assertTrue(any("red.md" in e and "B020" in e for e in errors), errors)

        missing_times = """# Red cards

# List

## B020: Missing red count

- Dates: 2026-12-30, 2026-12-31
- Status: open
- Check: `echo ok`
"""
        errors = self.cards.check_lists(VALID_YELLOW, missing_times, "yellow.md", "red.md")
        self.assertTrue(any("red.md" in e and "B020" in e for e in errors), errors)

    def test_red_card_without_check(self):
        without_field = """# Red cards

# List

## B021: Missing check

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: open
"""
        errors = self.cards.check_lists(VALID_YELLOW, without_field, "yellow.md", "red.md")
        self.assertTrue(any("red.md" in e and "B021" in e for e in errors), errors)

        for bad_check in ["", "``", "`unclosed"]:
            red = f"""# Red cards

# List

## B021: Empty check

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: open
- Check: {bad_check}
"""
            errors = self.cards.check_lists(VALID_YELLOW, red, "yellow.md", "red.md")
            self.assertTrue(any("red.md" in e and "B021" in e for e in errors), errors)

    def test_card_without_dates_or_unreadable_dates(self):
        no_dates = """# Yellow cards

# List

## B030: No dates

- Times seen: 1
- Status: open
"""
        errors = self.cards.check_lists(no_dates, VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e and "B030" in e for e in errors), errors)

        for bad_dates in ["", "yesterday", "2026-13-40", "2026-12-30,"]:
            yellow = f"""# Yellow cards

# List

## B030: Bad dates

- Times seen: 1
- Dates: {bad_dates}
- Status: open
"""
            errors = self.cards.check_lists(yellow, VALID_RED, "yellow.md", "red.md")
            self.assertTrue(any("yellow.md" in e and "B030" in e for e in errors), errors)

    def test_card_with_invalid_status(self):
        for status_line in ["- Status: closed", "- Status: ", ""]:
            yellow = f"""# Yellow cards

# List

## B031: Bad status

- Times seen: 1
- Dates: 2026-12-30
{status_line}
"""
            errors = self.cards.check_lists(yellow, VALID_RED, "yellow.md", "red.md")
            self.assertTrue(any("yellow.md" in e and "B031" in e for e in errors), errors)

    def test_red_card_dates_count_mismatch(self):
        red = """# Red cards

# List

## B032: Wrong date count

- Times seen: 3
- Dates: 2026-12-30, 2026-12-31
- Status: open
- Check: `echo ok`
"""
        errors = self.cards.check_lists(VALID_YELLOW, red, "yellow.md", "red.md")
        self.assertTrue(any("red.md" in e and "B032" in e for e in errors), errors)

    def test_fixed_card_without_tests(self):
        yellow = """# Yellow cards

# List

## B033: Fixed without tests

- Times seen: 1
- Dates: 2026-12-30
- Status: fixed
"""
        errors = self.cards.check_lists(yellow, VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e and "B033" in e for e in errors), errors)

        red = """# Red cards

# List

## B034: Fixed red without tests

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: fixed
- Check: `echo ok`
"""
        errors = self.cards.check_lists(VALID_YELLOW, red, "yellow.md", "red.md")
        self.assertTrue(any("red.md" in e and "B034" in e for e in errors), errors)

    def test_duplicate_number_across_lists(self):
        red = """# Red cards

# List

## B001: Same number as yellow

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: open
- Check: `echo ok`
"""
        errors = self.cards.check_lists(VALID_YELLOW, red, "yellow.md", "red.md")
        self.assertTrue(any("red.md" in e and "B001" in e for e in errors), errors)

    def test_duplicate_number_within_same_list(self):
        yellow = """# Yellow cards

# List

## B001: First

- Times seen: 1
- Dates: 2026-12-30
- Status: open

## B001: Second

- Times seen: 1
- Dates: 2026-12-31
- Status: open
"""
        errors = self.cards.check_lists(yellow, VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e and "B001" in e for e in errors), errors)

    def test_missing_or_empty_list_heading(self):
        no_list_heading = """# Yellow cards

## B001: No list heading

- Times seen: 1
- Dates: 2026-12-30
- Status: open
"""
        errors = self.cards.check_lists(no_list_heading, VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e for e in errors), errors)

        errors_empty = self.cards.check_lists("", VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e for e in errors), errors_empty)

        errors_missing = self.cards.check_lists(None, VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e for e in errors_missing), errors_missing)

    def test_unclosed_code_fence(self):
        yellow = """# Yellow cards

```
## B001: Never closed

# List
"""
        errors = self.cards.check_lists(yellow, VALID_RED, "yellow.md", "red.md")
        self.assertTrue(any("yellow.md" in e and "3" in e for e in errors), errors)

    def test_invalid_headings_outside_fences(self):
        bad_headings = [
            "##B001: x",
            "### B001: x",
            "# B001: x",
            "## b001: x",
            "  ## B001: x",
            "## B001 x",
            "## Not a card",
            "  # List",
            "#List",
        ]
        for heading in bad_headings:
            yellow = f"# Yellow cards\n\n# List\n\n{heading}\n"
            errors = self.cards.check_lists(yellow, VALID_RED, "yellow.md", "red.md")
            self.assertTrue(errors, f"expected error for heading {heading!r}")
            self.assertTrue(
                any("yellow.md" in e and "5" in e for e in errors),
                f"expected file and line 5 for heading {heading!r}, got {errors}",
            )

    def test_cli_passing_and_failing_red_checks(self):
        py = sys.executable
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            quality = root / "quality"
            quality.mkdir()
            (quality / "yellow-card.md").write_text(VALID_YELLOW, encoding="utf-8")

            passing_red = f"""# Red cards

# List

## B100: Passing check

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: fixed
- Tests: `test_ok.gd` `test_ok`
- Check: `"{py}" -c "import sys; sys.exit(0)"`
"""
            (quality / "red-card.md").write_text(passing_red, encoding="utf-8")
            result = subprocess.run(
                [py, str(CARDS_PATH), "--root", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("PASS", result.stdout)
            self.assertIn("B100", result.stdout)
            self.assertIn("Passing check", result.stdout)

            mixed_red = f"""# Red cards

# List

## B101: Failing check

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: fixed
- Tests: `test_fail.gd` `test_fail`
- Check: `"{py}" -c "import sys; print('CHECK_BOOM'); sys.exit(1)"`

## B102: Passing second check

- Times seen: 2
- Dates: 2026-12-30, 2026-12-31
- Status: fixed
- Tests: `test_ok.gd` `test_ok`
- Check: `"{py}" -c "import sys; sys.exit(0)"`
"""
            (quality / "red-card.md").write_text(mixed_red, encoding="utf-8")
            result_fail = subprocess.run(
                [py, str(CARDS_PATH), "--root", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result_fail.returncode, 1, result_fail.stdout + result_fail.stderr)
            self.assertIn("FAIL", result_fail.stdout)
            self.assertIn("B101", result_fail.stdout)
            self.assertIn("Failing check", result_fail.stdout)
            self.assertIn("CHECK_BOOM", result_fail.stdout)
            self.assertIn("PASS", result_fail.stdout)
            self.assertIn("B102", result_fail.stdout)
            self.assertIn("Passing second check", result_fail.stdout)

            result_format = subprocess.run(
                [py, str(CARDS_PATH), "--root", str(root), "--format"],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result_format.returncode, 0, result_format.stdout + result_format.stderr)

    def test_cli_format_error_exits_one(self):
        py = sys.executable
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            quality = root / "quality"
            quality.mkdir()
            (quality / "yellow-card.md").write_text(VALID_YELLOW, encoding="utf-8")
            result = subprocess.run(
                [py, str(CARDS_PATH), "--root", str(root)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
