"""Worked example — synthetic numbers only, paper trading, no orders.

Run from the repo root:
    PYTHONPATH=src python3 examples/example_usage.py

Shows the three questions this library can answer honestly:
1. Is a hypothetical spread still positive after fees + slippage?
2. How bad was the worst peak-to-trough drop of a (synthetic) equity curve?
3. Would a 10 % drawdown kill-switch have stopped the simulation?
"""

from paper_spread_scanner import (
    KillSwitch,
    gross_spread_bps,
    max_drawdown,
    net_spread_bps,
)

# 1) Spread check: +5 bps gross looks like an opportunity; after the
#    default cost model (10 bps fee + 5 bps slippage per side) it is not.
buy, sell = 100_000.0, 100_050.0  # synthetic BTC/USDC-style prices
print(f"Gross spread: {gross_spread_bps(buy, sell):+.1f} bps")
print(f"Net spread:   {net_spread_bps(buy, sell):+.1f} bps  (measurement only)")

# Cheaper costs change the answer — state your assumptions, always:
print(
    "Net at 1+1 bps/side:",
    f"{net_spread_bps(buy, sell, fee_bps_per_side=1.0, slippage_bps_per_side=1.0):+.1f} bps",
)

# 2) Drawdown of a synthetic equity curve (virtual USDC, not real money).
curve = [10_000.0, 10_120.0, 9_980.0, 10_050.0, 9_700.0]
print(f"\nMax drawdown of demo curve: {max_drawdown(curve) * 100:.2f} %")

# 3) Kill-switch: latches on at -10 % from the peak and stays on
#    until an explicit reset() after review.
switch = KillSwitch(max_drawdown_pct=10.0)
for equity in [10_000.0, 9_500.0, 9_000.0, 11_000.0]:
    print(f"equity {equity:,.0f} -> kill-switch active: {switch.update(equity)}")
print(f"Reason: {switch.reason}")
