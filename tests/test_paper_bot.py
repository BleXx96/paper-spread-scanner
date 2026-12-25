import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bot"))
import paper_bot as bot


def candles(closes, volume=100.0):
    return [{"ts": i, "open": c, "high": c * 1.001, "low": c * 0.999,
             "close": c, "volume": volume} for i, c in enumerate(closes)]



class PaperBotTests(unittest.TestCase):
    def test_rsi_bounds(self):
        assert bot.rsi([float(i) for i in range(40)]) == 100.0
        assert bot.rsi([float(40 - i) for i in range(40)]) < 1.0


    def test_ema_and_atr(self):
        assert bot.ema([10.0] * 60, 20) == 10.0
        assert bot.atr(candles([100.0] * 60)) > 0


    def test_position_size_risk_and_cap(self):
        qty, notional, risk = bot.position_size(1000.0, 100.0, 99.0)
        assert abs(risk - 2.5) < 1e-9 and abs(qty - 2.5) < 1e-9
        qty, notional, risk = bot.position_size(1000.0, 100.0, 99.9)  # tight stop
        assert notional <= 340.0 + 1e-9  # 34% cap binds


    def test_fee_veto(self):
        assert bot.fee_veto(notional=340.0, risk_amount=1.0) is True   # 0.68 fee > 0.20R
        assert bot.fee_veto(notional=100.0, risk_amount=2.5) is False  # 0.20 fee = 0.08R


    def test_trail_stages(self):
        pos = {"entry": 100.0, "initial_stop": 99.0, "stop": 99.0,
               "target": 102.0, "locked_r": -1, "best": 100.0}
        assert bot.trail_update(pos, 100.5) is None
        assert "breakeven" in bot.trail_update(pos, 100.8)
        assert pos["stop"] > 100.0
        assert "+0.5R" in bot.trail_update(pos, 101.3)
        assert pos["stop"] == 100.5
        assert "+1R" in bot.trail_update(pos, 101.8)
        assert pos["stop"] == 101.0 and pos["target"] == 103.0
        assert bot.trail_update(pos, 101.9) is None  # no repeat events


    def test_no_signal_in_flat_market(self):
        signal, _ = bot.find_signal(candles([100.0] * 80))
        assert signal is None


    def test_dip_signal(self):
        # long uptrend, then a dip with a green reversal candle
        closes = [100 + i * 0.5 for i in range(60)]
        closes += [128, 125, 122, 120, 118, 116, 114, 112, 111, 110.5, 110, 111]
        cs = candles(closes)
        cs[-1]["open"] = 110.2  # green reversal
        signal, info = bot.find_signal(cs)
        assert info["ema20"] > info["ema50"]
        assert signal in ("dip", None)  # RSI gate decides; never breakout here
        if info["rsi"] <= 42:
            assert signal == "dip"


if __name__ == '__main__':
    unittest.main()
