"""Paper-/Spread-Scanner.

Offline per Standard, keine API-Keys, keine Orders, keine Transaktionen.
Nur Messung und Simulation mit virtuellem Kapital (Paper-Trading).
"""

__version__ = "0.2.0"

from .core import (
    KillSwitch,
    break_even_spread_bps,
    fee_amount,
    gross_spread_bps,
    max_drawdown,
    net_spread,
    net_spread_bps,
)

__all__ = [
    "KillSwitch",
    "break_even_spread_bps",
    "fee_amount",
    "gross_spread_bps",
    "max_drawdown",
    "net_spread",
    "net_spread_bps",
]
