"""Testbare Kernlogik des Paper-/Spread-Scanners.

Reine Funktionen ohne Netz, ohne API-Keys, ohne Orders.
Einheiten: Preise in USDC, Beträge in USDC, Raten in Basispunkten (bps),
wobei 1 bps = 0,01 % = 0,0001.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

BPS = 10_000.0  # 10.000 bps = 100 %


def _require_finite(name: str, value: float) -> None:
    # NaN/inf würden Vergleiche und damit Drawdown/Kill-Switch aushebeln.
    if not math.isfinite(value):
        raise ValueError(f"{name} muss endlich sein (kein NaN/inf): {value!r}")


def _require_non_negative(name: str, value: float) -> None:
    _require_finite(name, value)
    if value < 0:
        raise ValueError(f"{name} darf nicht negativ sein: {value!r}")


def _require_positive(name: str, value: float) -> None:
    _require_finite(name, value)
    if value <= 0:
        raise ValueError(f"{name} muss positiv sein: {value!r}")


def _require_cost_bps(fee_bps: float, slippage_bps: float) -> float:
    """Gesamtkosten je Seite prüfen; >= 100 % je Seite ist kein sinnvolles Modell."""
    _require_non_negative("fee_bps_per_side", fee_bps)
    _require_non_negative("slippage_bps_per_side", slippage_bps)
    cost_bps = fee_bps + slippage_bps
    if cost_bps >= BPS:
        raise ValueError(
            f"Gebühr+Slippage je Seite muss < 10000 bps (100 %) sein: {cost_bps!r}"
        )
    return cost_bps


def fee_amount(notional: float, fee_bps: float) -> float:
    """Gebühr auf einen Nominalbetrag.

    Beispiel: fee_amount(10_000, 10) == 10.0  (10 bps von 10.000 USDC).
    """
    _require_non_negative("notional", notional)
    _require_non_negative("fee_bps", fee_bps)
    if fee_bps > BPS:
        raise ValueError(f"fee_bps darf 10000 bps (100 %) nicht übersteigen: {fee_bps!r}")
    return notional * fee_bps / BPS


def gross_spread_bps(buy_price: float, sell_price: float) -> float:
    """Brutto-Spread in bps relativ zum Kaufpreis, vor allen Kosten."""
    _require_positive("buy_price", buy_price)
    _require_positive("sell_price", sell_price)
    return (sell_price - buy_price) / buy_price * BPS


def net_spread_bps(
    buy_price: float,
    sell_price: float,
    fee_bps_per_side: float = 10.0,
    slippage_bps_per_side: float = 5.0,
) -> float:
    """Netto-Spread in bps nach Gebühren und Slippage beider Seiten.

    Modell: Effektiver Kaufpreis steigt um Gebühr+Slippage,
    effektiver Verkaufspreis sinkt um Gebühr+Slippage.
    """
    _require_positive("buy_price", buy_price)
    _require_positive("sell_price", sell_price)
    cost_bps = _require_cost_bps(fee_bps_per_side, slippage_bps_per_side)
    effective_buy = buy_price * (1 + cost_bps / BPS)
    effective_sell = sell_price * (1 - cost_bps / BPS)
    return (effective_sell - effective_buy) / effective_buy * BPS


def break_even_spread_bps(
    fee_bps_per_side: float = 10.0,
    slippage_bps_per_side: float = 5.0,
) -> float:
    """Brutto-Spread in bps, der nach Kosten genau bei null landet.

    Beantwortet ohne Vorwissen: "Wie groß muss der Spread mindestens
    sein, damit er Gebühren + Slippage beider Seiten überlebt?"
    Mit Kostenanteil c je Seite gilt (1 + brutto) * (1 - c) == (1 + c),
    also brutto = 2c / (1 - c). Standardkosten (10 + 5 bps/Seite)
    ergeben ≈ 30,05 bps — ein +5-bps-Spread reicht dafür bei weitem nicht.

    Nur Messung, kein Handelssignal. Netzwerk-/Transfer-/Withdrawal-
    Kosten, Funding und Steuern sind NICHT enthalten.
    """
    cost_bps = _require_cost_bps(fee_bps_per_side, slippage_bps_per_side)
    c = cost_bps / BPS
    return 2.0 * c / (1.0 - c) * BPS


def net_spread(
    buy_price: float,
    sell_price: float,
    quantity: float,
    fee_bps_per_side: float = 10.0,
    slippage_bps_per_side: float = 5.0,
) -> float:
    """Netto-Ergebnis in USDC für `quantity` Einheiten, nach allen Kosten.

    Positiv nur, wenn der Spread Gebühren und Slippage beider Seiten übersteigt.
    Netzwerk-/Transfer-/Withdrawal-Kosten, Funding und Steuern sind hier
    NICHT enthalten und müssten gesondert modelliert werden.
    Dies ist eine Simulationsrechnung, keine Order und kein Handelssignal.
    """
    _require_positive("buy_price", buy_price)
    _require_positive("sell_price", sell_price)
    _require_non_negative("quantity", quantity)
    cost_bps = _require_cost_bps(fee_bps_per_side, slippage_bps_per_side)
    effective_buy = buy_price * (1 + cost_bps / BPS)
    effective_sell = sell_price * (1 - cost_bps / BPS)
    return (effective_sell - effective_buy) * quantity


def max_drawdown(equity_curve: list[float]) -> float:
    """Maximaler Drawdown als Anteil (0.0 bis 1.0) vom jeweiligen Hoch.

    Beispiel: max_drawdown([100, 120, 90, 110]) == 0.25  (120 -> 90).
    Leere Kurve oder nur ein Punkt ergibt 0.0.
    """
    peak = 0.0
    worst = 0.0
    for equity in equity_curve:
        _require_non_negative("equity", equity)
        if equity > peak:
            peak = equity
        if peak > 0:
            worst = max(worst, (peak - equity) / peak)
    return worst


@dataclass
class KillSwitch:
    """Stoppt die Simulation bei Drawdown-Limit oder manuellem Eingriff.

    Standard: 10 % Drawdown vom Hoch.
    Einmal ausgelöst, bleibt der Kill-Switch aktiv, bis er nach einem
    Review ausdrücklich per `reset()` zurückgesetzt wird.
    """

    max_drawdown_pct: float = 10.0
    triggered: bool = False
    reason: str | None = None
    _peak: float = field(default=0.0, repr=False)

    def __post_init__(self) -> None:
        _require_finite("max_drawdown_pct", self.max_drawdown_pct)
        if not 0 < self.max_drawdown_pct <= 100:
            raise ValueError(
                f"max_drawdown_pct muss in (0, 100] liegen: {self.max_drawdown_pct!r}"
            )

    def update(self, equity: float) -> bool:
        """Equity melden; gibt True zurück, wenn der Kill-Switch aktiv ist."""
        _require_non_negative("equity", equity)
        if self.triggered:
            return True
        if equity > self._peak:
            self._peak = equity
        if self._peak > 0:
            drawdown_pct = (self._peak - equity) / self._peak * 100
            if drawdown_pct >= self.max_drawdown_pct:
                self.trigger(
                    f"Drawdown-Limit erreicht: {drawdown_pct:.2f} % "
                    f">= {self.max_drawdown_pct:.2f} % (Hoch {self._peak}, Equity {equity})"
                )
        return self.triggered

    def trigger(self, reason: str) -> None:
        """Manuell auslösen (z. B. Operator / QA / Sicherheitsverdacht)."""
        self.triggered = True
        self.reason = reason

    def reset(self) -> None:
        """Nur nach Review verwenden; setzt Hoch und Status zurück."""
        self.triggered = False
        self.reason = None
        self._peak = 0.0
