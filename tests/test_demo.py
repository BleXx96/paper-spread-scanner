"""Tests for the demo's --lang en|de option (docs/GOOD_FIRST_ISSUES.md, issue 3).

Run (from the repo root):
    PYTHONPATH=src python3 -m unittest discover -s tests -v
"""

import contextlib
import io
import unittest

from paper_spread_scanner.demo import main, parse_args, run_demo


def demo_output(*argv: str) -> str:
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        main(list(argv))
    return buffer.getvalue()


class TestDemoLanguage(unittest.TestCase):
    def test_default_language_is_english(self):
        self.assertEqual(parse_args([]).lang, "en")
        self.assertEqual(demo_output(), demo_output("--lang", "en"))

    def test_english_net_negative_verdict_for_plus_5_bps_example(self):
        output = demo_output("--lang", "en")
        self.assertIn("synthetic prices, no orders, no keys", output)
        # +5 bps gross becomes -25 bps net: verdict must say not positive.
        line = next(l for l in output.splitlines() if "gross +5.0 bps" in l)
        self.assertIn("net -25.0 bps", line)
        self.assertIn("net not positive", line)
        self.assertNotIn("Kauf", output)

    def test_german_net_negative_verdict_for_plus_5_bps_example(self):
        output = demo_output("--lang", "de")
        self.assertIn("synthetische Preise, keine Orders, keine Keys", output)
        line = next(l for l in output.splitlines() if "brutto +5.0 bps" in l)
        self.assertIn("netto -25.0 bps", line)
        self.assertIn("netto nicht positiv", line)

    def test_numbers_identical_in_both_languages(self):
        for token in ("+5.0 bps", "-25.0 bps", "+40.0 bps", "+9.9 bps",
                      "-33.3 bps", "-63.2 bps", "4.15 %", "10,000 USDC"):
            self.assertIn(token, demo_output("--lang", "en"))
            self.assertIn(token, demo_output("--lang", "de"))

    def test_invalid_language_rejected_by_argparse(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as ctx:
                parse_args(["--lang", "fr"])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("invalid choice: 'fr'", stderr.getvalue())

    def test_run_demo_rejects_unknown_language(self):
        with self.assertRaises(ValueError):
            run_demo("fr")


if __name__ == "__main__":
    unittest.main()
