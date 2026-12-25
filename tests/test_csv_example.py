"""Tests der CSV-Parsing-Logik des Beispiels (examples/csv_spread_check.py).

Ausführen (aus dem Repo-Root):
    PYTHONPATH=src python3 -m unittest discover -s tests -v
"""

import importlib.util
import sys
import unittest
from pathlib import Path

EXAMPLE = Path(__file__).resolve().parent.parent / "examples" / "csv_spread_check.py"
SAMPLE = EXAMPLE.with_name("sample_quotes.csv")

_spec = importlib.util.spec_from_file_location("csv_spread_check", EXAMPLE)
csv_spread_check = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = csv_spread_check  # dataclass braucht das Modul registriert
_spec.loader.exec_module(csv_spread_check)
parse_quotes = csv_spread_check.parse_quotes


class TestParseQuotes(unittest.TestCase):
    def test_parses_synthetic_rows_and_skips_comments(self):
        quotes, errors = parse_quotes([
            "# SYNTHETIC sample data - invented prices",
            "pair,buy_price,sell_price",
            "SYNTH-BTC/USDC,100000.00,100050.00",
            "",
            "SYNTH-ETH/USDC,3000.00,3001.50",
        ])
        self.assertEqual(errors, [])
        self.assertEqual(len(quotes), 2)
        self.assertEqual(quotes[0].pair, "SYNTH-BTC/USDC")
        self.assertAlmostEqual(quotes[0].buy_price, 100_000.0)
        self.assertAlmostEqual(quotes[1].sell_price, 3_001.50)

    def test_malformed_rows_report_errors_instead_of_raising(self):
        quotes, errors = parse_quotes([
            "pair,buy_price,sell_price",
            "SYNTH-A/USDC,,100.00",          # fehlender Preis
            "SYNTH-B/USDC,abc,100.00",       # nicht numerisch
            "SYNTH-C/USDC,-5.00,100.00",     # negativ
            "SYNTH-D/USDC,100.00",           # Spalte fehlt
            "SYNTH-E/USDC,100.00,100.40",    # gültig
        ])
        self.assertEqual([q.pair for q in quotes], ["SYNTH-E/USDC"])
        self.assertEqual(len(errors), 4)
        joined = "\n".join(errors)
        self.assertIn("missing buy_price", joined)
        self.assertIn("not a number", joined)
        self.assertIn("must be positive", joined)
        self.assertIn("expected 3 columns", joined)

    def test_wrong_or_missing_header_is_an_error(self):
        _, errors = parse_quotes(["buy,sell", "100.00,101.00"])
        self.assertEqual(len(errors), 1)
        self.assertIn("expected header", errors[0])
        _, errors = parse_quotes([])
        self.assertEqual(len(errors), 1)
        self.assertIn("empty input", errors[0])

    def test_bundled_sample_is_labelled_synthetic_and_parses(self):
        text = SAMPLE.read_text(encoding="utf-8")
        self.assertIn("SYNTHETIC", text.splitlines()[0])
        quotes, errors = parse_quotes(text.splitlines())
        self.assertEqual(errors, [])
        self.assertTrue(5 <= len(quotes) <= 8)


if __name__ == "__main__":
    unittest.main()
