import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
FENCE_OPEN = re.compile(r"^[ \t]*(`{3,}|~{3,})")
CARD_HEADING = re.compile(r"^## (B\d{3,}): (\S.*)$")
LEVEL1_HEADING = re.compile(r"^# (?!#)(\S.*)$")
CARD_NUMBER_IN_TEXT = re.compile(r"\b[Bb]\d+\b")
FIELD_LINE = re.compile(r"^- ([A-Za-z][A-Za-z ]*):(.*)$")
ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
AT_ONCE = 2


@dataclass
class Card:
    number: str
    title: str
    line: int
    fields: dict[str, str] = field(default_factory=dict)

    @property
    def check_command(self):
        return extract_check(self.fields.get("Check"))


def extract_check(raw):
    if raw is None or not raw:
        return None
    if raw.startswith("`") or raw.endswith("`"):
        if len(raw) >= 2 and raw.startswith("`") and raw.endswith("`"):
            inner = raw[1:-1].strip()
            return inner if inner else None
        return None
    return raw


def parse_dates(raw):
    if not raw:
        return None
    parts = [part.strip() for part in raw.split(",")]
    for part in parts:
        if not ISO_DATE.fullmatch(part):
            return None
        try:
            date.fromisoformat(part)
        except ValueError:
            return None
    return parts


def parse_times_seen(raw):
    if raw is None or not re.fullmatch(r"\d+", raw):
        return None
    return int(raw)


def parse_cards(text, filename="list.md"):
    if text is None:
        return [], [f"{filename}: missing or unreadable"]
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    cards = []
    errors = []
    has_list_heading = False
    fence_char = None
    fence_len = 0
    fence_line = 0
    current = None

    for line_no, line in enumerate(normalized.split("\n"), start=1):
        if fence_char is not None:
            if re.match(rf"^[ \t]*{re.escape(fence_char)}{{{fence_len},}}[ \t]*$", line):
                fence_char = None
            continue

        fence_match = FENCE_OPEN.match(line)
        if fence_match:
            marker = fence_match.group(1)
            fence_char = marker[0]
            fence_len = len(marker)
            fence_line = line_no
            continue

        if line.lstrip().startswith("#"):
            card_match = CARD_HEADING.match(line)
            if card_match:
                current = Card(card_match.group(1), card_match.group(2).strip(), line_no)
                cards.append(current)
                continue
            current = None
            level1_match = LEVEL1_HEADING.match(line)
            if level1_match and not CARD_NUMBER_IN_TEXT.search(level1_match.group(1)):
                if line.rstrip() == "# List":
                    has_list_heading = True
                continue
            errors.append(f"{filename}:{line_no}: invalid heading: {line.strip()}")
            continue

        if current is not None:
            field_match = FIELD_LINE.match(line)
            if field_match:
                current.fields[field_match.group(1).strip()] = field_match.group(2).strip()

    if fence_char is not None:
        errors.append(f"{filename}:{fence_line}: unclosed code fence")
    if not has_list_heading:
        errors.append(f"{filename}:1: missing '# List' heading")

    return cards, errors


def check_card_fields(cards, filename, is_red):
    errors = []
    for card in cards:
        times_seen = parse_times_seen(card.fields.get("Times seen"))
        if times_seen is None:
            errors.append(f"{filename}:{card.line} ({card.number}): missing or unreadable Times seen")
        elif is_red and times_seen < 2:
            errors.append(f"{filename}:{card.line} ({card.number}): red card must be seen at least 2 times, got {times_seen}")
        elif not is_red and times_seen != 1:
            errors.append(f"{filename}:{card.line} ({card.number}): yellow card must be seen exactly 1 time, got {times_seen}")

        dates = parse_dates(card.fields.get("Dates"))
        if dates is None:
            errors.append(f"{filename}:{card.line} ({card.number}): missing or unreadable Dates")
        elif is_red and times_seen is not None and len(dates) != times_seen:
            errors.append(f"{filename}:{card.line} ({card.number}): Dates has {len(dates)} entries, expected {times_seen}")

        status = card.fields.get("Status")
        if status not in ("open", "fixed"):
            errors.append(f"{filename}:{card.line} ({card.number}): Status must be 'open' or 'fixed'")
        elif status == "fixed" and not card.fields.get("Tests"):
            errors.append(f"{filename}:{card.line} ({card.number}): fixed card must have Tests")

        if is_red and card.check_command is None:
            errors.append(f"{filename}:{card.line} ({card.number}): red card must have Check")

    return errors


def check_lists(yellow_text, red_text, yellow_name="quality/yellow-card.md", red_name="quality/red-card.md"):
    yellow_cards, yellow_errors = parse_cards(yellow_text, yellow_name)
    red_cards, red_errors = parse_cards(red_text, red_name)
    errors = [*yellow_errors, *red_errors]
    errors.extend(check_card_fields(yellow_cards, yellow_name, False))
    errors.extend(check_card_fields(red_cards, red_name, True))

    seen = {}
    for filename, cards in [(yellow_name, yellow_cards), (red_name, red_cards)]:
        for card in cards:
            if card.number in seen:
                first_file, first_line = seen[card.number]
                errors.append(
                    f"{filename}:{card.line} ({card.number}): duplicate card number (already in {first_file}:{first_line})"
                )
            else:
                seen[card.number] = (filename, card.line)

    return errors


def read_text_or_none(path):
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeDecodeError):
        return None


def run_check(card, root):
    result = subprocess.run(card.check_command, cwd=root, shell=True, capture_output=True)
    stdout = result.stdout.decode("utf-8", "replace")
    stderr = result.stderr.decode("utf-8", "replace")
    parts = [part.rstrip() for part in (stdout, stderr) if part.strip()]
    return card, result.returncode == 0, "\n".join(parts)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()

    root = args.root.resolve()
    yellow_name = "quality/yellow-card.md"
    red_name = "quality/red-card.md"
    yellow_text = read_text_or_none(root / yellow_name)
    red_text = read_text_or_none(root / red_name)

    errors = check_lists(yellow_text, red_text, yellow_name, red_name)
    if errors:
        for error in errors:
            print(error)
        raise SystemExit(1)

    if args.format:
        print("Card lists OK")
        raise SystemExit(0)

    red_cards, _ = parse_cards(red_text, red_name)
    with ThreadPoolExecutor(max_workers=AT_ONCE) as pool:
        results = list(pool.map(lambda card: run_check(card, root), red_cards))

    failed = 0
    for card, passed, output in results:
        if passed:
            print(f"PASS {card.number}: {card.title}")
        else:
            failed += 1
            print(f"FAIL {card.number}: {card.title}")
            if output:
                print(output)

    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
