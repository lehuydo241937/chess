import contextlib
import importlib.util
import io
import math
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
BALANCE_PATH = ROOT / "tools" / "sim" / "balance.py"


def load_balance():
    spec = importlib.util.spec_from_file_location("balance", BALANCE_PATH)
    module = importlib.util.module_from_spec(spec)
    sys.modules["balance"] = module
    spec.loader.exec_module(module)
    return module


def two_deck_rows(won_a, won_b):
    return [(0, 1, won_a, won_b, 0, (won_a + won_b) * 10)]


class TestBalance(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.balance = load_balance()

    def test_goal_constant(self):
        self.assertEqual(self.balance.GOAL, (45.0, 55.0))

    def test_outside_above_and_below(self):
        names = ["Stim Mania", "Balanced", "Wings and Claws"]
        rates = [0.609, 0.50, 0.432]
        result = self.balance.outside(rates, names)
        self.assertEqual(result, [("Stim Mania", 60.9), ("Wings and Claws", 43.2)])

    def test_outside_borders_and_rounding(self):
        names = [
            "Below",
            "RoundsUpToLow",
            "ExactLow",
            "ExactHigh",
            "RoundsDownToHigh",
            "Above",
        ]
        rates = [0.4494, 0.4496, 0.45, 0.55, 0.5504, 0.5506]
        result = self.balance.outside(rates, names)
        self.assertEqual(result, [("Below", 44.9), ("Above", 55.1)])

    def test_outside_nan_counts_as_outside(self):
        names = ["Checked", "Unchecked"]
        rates = [0.5, math.nan]
        result = self.balance.outside(rates, names)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0][0], "Unchecked")
        self.assertTrue(math.isnan(result[0][1]))

    def test_outside_order_and_no_side_effects(self):
        names = ["First", "Second", "Third", "Fourth", "Fifth"]
        rates = [0.551, 0.50, math.nan, 0.449, 0.70]
        rates_copy = list(rates)
        names_copy = list(names)
        result = self.balance.outside(rates, names)
        self.assertEqual([name for name, _ in result], ["First", "Third", "Fourth", "Fifth"])
        self.assertEqual(result[0], ("First", 55.1))
        self.assertTrue(math.isnan(result[1][1]))
        self.assertEqual(result[2], ("Fourth", 44.9))
        self.assertEqual(result[3], ("Fifth", 70.0))
        self.assertEqual(names, names_copy)
        self.assertEqual(rates[0], rates_copy[0])
        self.assertEqual(rates[1], rates_copy[1])
        self.assertTrue(math.isnan(rates[2]))
        self.assertEqual(rates[3], rates_copy[3])
        self.assertEqual(rates[4], rates_copy[4])

    def test_outside_custom_goal(self):
        names = ["Low", "Mid", "High"]
        rates = [0.47, 0.50, 0.53]
        self.assertEqual(
            self.balance.outside(rates, names, goal=(48.0, 52.0)),
            [("Low", 47.0), ("High", 53.0)],
        )

    def test_goal_all_inside_returns_zero_and_plays_all_levels(self):
        calls = []
        names = ["Alpha", "Beta"]

        def fake_play(changes=(), games=100, level=1, seed=1, threads=None, only=-1):
            calls.append((changes, games, level, seed, threads))
            return two_deck_rows(50, 50), names

        buf = io.StringIO()
        with mock.patch.object(self.balance, "build"), \
                mock.patch.object(self.balance, "play", side_effect=fake_play), \
                contextlib.redirect_stdout(buf):
            code = self.balance.main([
                "goal",
                "--games", "250",
                "--seed", "7",
                "--threads", "4",
                "--level", "2",
                "--set", "card.infest.cost=2",
            ])

        self.assertEqual(code, 0)
        self.assertEqual([c[2] for c in calls], [0, 1, 2])
        for changes, games, _, seed, threads in calls:
            self.assertEqual(changes, ["card.infest.cost=2"])
            self.assertEqual(games, 250)
            self.assertEqual(seed, 7)
            self.assertEqual(threads, 4)
        out = buf.getvalue()
        self.assertIn("Easy:", out)
        self.assertIn("Normal:", out)
        self.assertIn("Hard:", out)
        self.assertEqual(out.count("All decks are between 45.0 and 55.0 %."), 3)
        self.assertNotIn("OUTSIDE:", out)

    def test_goal_outside_only_on_first_level_plays_all_three_and_returns_one(self):
        calls = []
        names = ["Stim Mania", "Wings and Claws"]

        def fake_play(changes=(), games=100, level=1, seed=1, threads=None, only=-1):
            calls.append(level)
            if level == 0:
                return two_deck_rows(609, 391), names
            return two_deck_rows(500, 500), names

        buf = io.StringIO()
        with mock.patch.object(self.balance, "build"), \
                mock.patch.object(self.balance, "play", side_effect=fake_play), \
                contextlib.redirect_stdout(buf):
            code = self.balance.main(["goal"])

        self.assertEqual(code, 1)
        self.assertEqual(calls, [0, 1, 2])
        out = buf.getvalue()
        self.assertIn("OUTSIDE: Stim Mania 60.9 %", out)
        self.assertIn("OUTSIDE: Wings and Claws 39.1 %", out)
        self.assertEqual(out.count("All decks are between 45.0 and 55.0 %."), 2)

    def test_goal_outside_on_last_level_returns_one(self):
        calls = []
        names = ["Stim Mania", "Wings and Claws"]

        def fake_play(changes=(), games=100, level=1, seed=1, threads=None, only=-1):
            calls.append(level)
            if level == 2:
                return two_deck_rows(560, 440), names
            return two_deck_rows(500, 500), names

        buf = io.StringIO()
        with mock.patch.object(self.balance, "build"), \
                mock.patch.object(self.balance, "play", side_effect=fake_play), \
                contextlib.redirect_stdout(buf):
            code = self.balance.main(["goal"])

        self.assertEqual(code, 1)
        self.assertEqual(calls, [0, 1, 2])
        out = buf.getvalue()
        self.assertEqual(out.count("All decks are between 45.0 and 55.0 %."), 2)
        self.assertIn("OUTSIDE: Stim Mania 56.0 %", out)
        self.assertIn("OUTSIDE: Wings and Claws 44.0 %", out)

    def test_goal_default_threads_without_flag(self):
        seen_threads = []

        def fake_play(changes=(), games=100, level=1, seed=1, threads=None, only=-1):
            seen_threads.append(threads)
            return two_deck_rows(50, 50), ["Alpha", "Beta"]

        for cpu, expected in [(32, 16), (8, 4), (3, 1), (1, 1), (None, 1)]:
            seen_threads.clear()
            buf = io.StringIO()
            with mock.patch.object(self.balance.os, "cpu_count", return_value=cpu), \
                    mock.patch.object(self.balance, "build"), \
                    mock.patch.object(self.balance, "play", side_effect=fake_play), \
                    contextlib.redirect_stdout(buf):
                code = self.balance.main(["goal"])
            self.assertEqual(code, 0)
            self.assertEqual(seen_threads, [expected, expected, expected])

    def test_play_default_threads_without_flag(self):
        for cpu, expected in [(32, "16"), (16, "8"), (5, "2"), (2, "1"), (1, "1"), (None, "1")]:
            with tempfile.TemporaryDirectory() as tmp:
                cfg = Path(tmp) / "config.txt"
                cfg.write_text("", encoding="utf-8")
                captured = []

                def fake_run(cmd, capture_output=False, text=False, check=False):
                    captured.append(cmd)
                    return types.SimpleNamespace(stdout="0 1 50 50 0 500\n", stderr="")

                with mock.patch.object(self.balance, "write", return_value=(cfg, ["Alpha", "Beta"])), \
                        mock.patch.object(self.balance.os, "cpu_count", return_value=cpu), \
                        mock.patch.object(self.balance.subprocess, "run", side_effect=fake_run):
                    self.balance.play(games=10, level=1, seed=1, threads=0)

                self.assertEqual(len(captured), 1)
                self.assertEqual(captured[0][6], expected)

    def test_play_keeps_explicit_threads(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "config.txt"
            cfg.write_text("", encoding="utf-8")
            captured = []

            def fake_run(cmd, capture_output=False, text=False, check=False):
                captured.append(cmd)
                return types.SimpleNamespace(stdout="0 1 50 50 0 500\n", stderr="")

            with mock.patch.object(self.balance, "write", return_value=(cfg, ["Alpha", "Beta"])), \
                    mock.patch.object(self.balance.os, "cpu_count", return_value=32), \
                    mock.patch.object(self.balance.subprocess, "run", side_effect=fake_run):
                self.balance.play(games=10, level=1, seed=1, threads=6)

            self.assertEqual(captured[0][6], "6")

    def test_about_mentions_goal(self):
        self.assertIn("balance.py goal", self.balance.ABOUT)
        result = subprocess.run(
            [sys.executable, str(BALANCE_PATH), "--help"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("balance.py goal", result.stdout)
        self.assertIn("goal", result.stdout)

    def test_goal_with_nan_deck_returns_one(self):
        names = ["Alpha", "Beta", "Missing"]

        def fake_play(changes=(), games=100, level=1, seed=1, threads=None, only=-1):
            return two_deck_rows(50, 50), names

        buf = io.StringIO()
        with mock.patch.object(self.balance, "build"), \
                mock.patch.object(self.balance, "play", side_effect=fake_play), \
                contextlib.redirect_stdout(buf):
            code = self.balance.main(["goal"])

        self.assertEqual(code, 1)
        self.assertIn("OUTSIDE: Missing nan %", buf.getvalue())

    def test_play_keeps_single_level_behaviour(self):
        calls = []

        def fake_play(changes=(), games=100, level=1, seed=1, threads=None, only=-1):
            calls.append((changes, games, level, seed, threads))
            return two_deck_rows(60, 40), ["Alpha", "Beta"]

        buf = io.StringIO()
        with mock.patch.object(self.balance, "build"), \
                mock.patch.object(self.balance, "play", side_effect=fake_play), \
                contextlib.redirect_stdout(buf):
            code = self.balance.main(["--level", "2", "--games", "50"])

        self.assertEqual(code, 0)
        self.assertEqual(calls, [([], 50, 2, 1, 0)])
        out = buf.getvalue()
        self.assertIn("Hard:", out)
        self.assertNotIn("OUTSIDE:", out)
        self.assertNotIn("All decks are between", out)


if __name__ == "__main__":
    unittest.main()
