"""Tests der Kernlogik — unittest, keine externen Abhängigkeiten.

Ausführen (aus dem Repo-Root):
    PYTHONPATH=src python3 -m unittest discover -s tests -v
"""

import unittest

from paper_spread_scanner.core import (
    KillSwitch,
    break_even_spread_bps,
    fee_amount,
    gross_spread_bps,
    max_drawdown,
    net_spread,
    net_spread_bps,
)


class TestFees(unittest.TestCase):
    def test_fee_amount(self):
        self.assertAlmostEqual(fee_amount(10_000.0, 10.0), 10.0)   # 10 bps
        self.assertAlmostEqual(fee_amount(10_000.0, 0.0), 0.0)
        self.assertAlmostEqual(fee_amount(0.0, 10.0), 0.0)

    def test_fee_amount_rejects_negative(self):
        with self.assertRaises(ValueError):
            fee_amount(-1.0, 10.0)
        with self.assertRaises(ValueError):
            fee_amount(100.0, -1.0)


class TestSpread(unittest.TestCase):
    def test_gross_spread_bps(self):
        self.assertAlmostEqual(gross_spread_bps(100.0, 101.0), 100.0)
        self.assertAlmostEqual(gross_spread_bps(100.0, 100.0), 0.0)
        self.assertLess(gross_spread_bps(100.0, 99.0), 0.0)

    def test_small_gross_spread_is_net_negative_after_costs(self):
        # +5 bps brutto, Kosten 15 bps/Seite -> netto negativ
        self.assertLess(net_spread_bps(100_000.0, 100_050.0), 0.0)
        self.assertLess(net_spread(100_000.0, 100_050.0, quantity=0.01), 0.0)

    def test_large_spread_can_be_net_positive(self):
        # +40 bps brutto, Kosten 15 bps/Seite -> netto positiv
        self.assertGreater(net_spread_bps(100_000.0, 100_400.0), 0.0)
        self.assertGreater(net_spread(100_000.0, 100_400.0, quantity=0.01), 0.0)

    def test_zero_costs_net_equals_gross_direction(self):
        net = net_spread(100.0, 101.0, quantity=2.0,
                         fee_bps_per_side=0.0, slippage_bps_per_side=0.0)
        self.assertAlmostEqual(net, 2.0)

    def test_rejects_invalid_prices(self):
        with self.assertRaises(ValueError):
            net_spread_bps(0.0, 100.0)
        with self.assertRaises(ValueError):
            net_spread(100.0, -1.0, quantity=1.0)


class TestBreakEvenSpread(unittest.TestCase):
    def test_zero_costs_break_even_is_zero(self):
        self.assertAlmostEqual(break_even_spread_bps(0.0, 0.0), 0.0)

    def test_default_costs_break_even_about_30_bps_and_net_zero(self):
        be = break_even_spread_bps()  # 10 + 5 bps/Seite
        self.assertAlmostEqual(be, 30.045, places=2)
        # Bei genau diesem Brutto-Spread ist netto ≈ 0 (Messung).
        self.assertAlmostEqual(net_spread_bps(100.0, 100.0 * (1 + be / 10_000)), 0.0, places=6)
        # Knapp darunter netto negativ, knapp darüber netto positiv.
        self.assertLess(net_spread_bps(100.0, 100.0 * (1 + (be - 1) / 10_000)), 0.0)
        self.assertGreater(net_spread_bps(100.0, 100.0 * (1 + (be + 1) / 10_000)), 0.0)

    def test_break_even_rejects_invalid_costs(self):
        for fee, slip in ((-1.0, 5.0), (float("nan"), 5.0), (10.0, float("inf")), (6_000.0, 6_000.0)):
            with self.assertRaises(ValueError):
                break_even_spread_bps(fee, slip)


class TestDrawdownAndKillSwitch(unittest.TestCase):
    def test_max_drawdown(self):
        self.assertAlmostEqual(max_drawdown([100.0, 120.0, 90.0, 110.0]), 0.25)
        self.assertAlmostEqual(max_drawdown([100.0, 110.0, 120.0]), 0.0)
        self.assertAlmostEqual(max_drawdown([]), 0.0)
        self.assertAlmostEqual(max_drawdown([10_000.0]), 0.0)

    def test_kill_switch_triggers_at_limit(self):
        switch = KillSwitch(max_drawdown_pct=10.0)
        self.assertFalse(switch.update(10_000.0))
        self.assertFalse(switch.update(9_500.0))   # -5 %
        self.assertTrue(switch.update(9_000.0))    # -10 % -> Limit erreicht
        self.assertTrue(switch.triggered)
        self.assertIn("Drawdown", switch.reason)

    def test_kill_switch_stays_triggered_until_reset(self):
        switch = KillSwitch(max_drawdown_pct=10.0)
        switch.update(10_000.0)
        switch.update(8_000.0)
        self.assertTrue(switch.update(12_000.0))   # Erholung setzt nicht zurück
        switch.reset()
        self.assertFalse(switch.triggered)
        self.assertFalse(switch.update(12_000.0))

    def test_manual_trigger(self):
        switch = KillSwitch()
        switch.trigger("Manueller Stopp durch Operator")
        self.assertTrue(switch.triggered)
        self.assertEqual(switch.reason, "Manueller Stopp durch Operator")

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            KillSwitch(max_drawdown_pct=0.0)
        with self.assertRaises(ValueError):
            KillSwitch(max_drawdown_pct=101.0)

    def test_kill_switch_uses_ratcheted_peak(self):
        switch = KillSwitch(max_drawdown_pct=10.0)
        self.assertFalse(switch.update(10_000.0))
        self.assertFalse(switch.update(12_000.0))   # neues Hoch
        self.assertFalse(switch.update(10_900.0))   # -9,17 % vom Hoch
        self.assertTrue(switch.update(10_800.0))    # -10 % vom Hoch 12.000


class TestInvalidNumbers(unittest.TestCase):
    """NaN/inf dürfen Validierung, Drawdown und Kill-Switch nicht aushebeln."""

    def test_nan_and_inf_rejected(self):
        nan, inf = float("nan"), float("inf")
        for bad in (nan, inf, -inf):
            with self.assertRaises(ValueError):
                fee_amount(bad, 10.0)
            with self.assertRaises(ValueError):
                net_spread_bps(bad, 100.0)
            with self.assertRaises(ValueError):
                max_drawdown([100.0, bad])
            with self.assertRaises(ValueError):
                KillSwitch().update(bad)
            with self.assertRaises(ValueError):
                KillSwitch(max_drawdown_pct=bad)

    def test_costs_at_or_above_100_percent_rejected(self):
        with self.assertRaises(ValueError):
            fee_amount(100.0, 10_001.0)
        with self.assertRaises(ValueError):
            net_spread(100.0, 101.0, quantity=1.0,
                       fee_bps_per_side=6_000.0, slippage_bps_per_side=6_000.0)


if __name__ == "__main__":
    unittest.main()
