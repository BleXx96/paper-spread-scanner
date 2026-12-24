"""Offline-Demo des Paper-/Spread-Scanners.

Standardlauf: komplett offline mit synthetischen Preisen, ohne API-Keys,
ohne Orders. Virtuelles Kapital: 10.000 USDC, nur BTC/USDC und ETH/USDC.

Öffentliche Endpunkte sind unten nur als Skeleton vorgesehen, klar getrennt
und werden standardmäßig NICHT aufgerufen. Netz/API wurde für diesen MVP
nicht als verlässlich vorausgesetzt.
"""

from __future__ import annotations

from .core import KillSwitch, gross_spread_bps, max_drawdown, net_spread, net_spread_bps

VIRTUAL_CAPITAL_USDC = 10_000.0
PAIRS = ("BTC/USDC", "ETH/USDC")

# Synthetische Demo-Quotierungen: (Paar, Kaufpreis/Ask Quelle A, Verkaufspreis/Bid Quelle B)
DEMO_QUOTES = [
    ("BTC/USDC", 100_000.0, 100_050.0),   # +5 bps brutto -> nach Kosten negativ
    ("BTC/USDC", 100_000.0, 100_400.0),   # +40 bps brutto -> nach Kosten positiv (Messung!)
    ("ETH/USDC", 3_000.0, 3_001.5),       # +5 bps brutto -> nach Kosten negativ
    ("ETH/USDC", 3_000.0, 2_990.0),       # negativer Spread
]

# Synthetische Equity-Kurve der Paper-Simulation (USDC)
DEMO_EQUITY_CURVE = [10_000.0, 10_120.0, 9_980.0, 10_050.0, 9_700.0]


def run_demo() -> None:
    print("Paper-/Spread-Scanner — Offline-Demo (keine Orders, keine Keys)")
    print(f"Virtuelles Kapital: {VIRTUAL_CAPITAL_USDC:,.0f} USDC | Paare: {', '.join(PAIRS)}")
    print("Annahmen: Gebühr 10 bps/Seite, Slippage 5 bps/Seite\n")

    for pair, buy, sell in DEMO_QUOTES:
        gross = gross_spread_bps(buy, sell)
        net_bps = net_spread_bps(buy, sell)
        # Positionsgröße rein rechnerisch: 1.000 USDC Nominal / Kaufpreis
        quantity = 1_000.0 / buy
        net_usdc = net_spread(buy, sell, quantity)
        verdict = "netto positiv (nur Messung)" if net_bps > 0 else "netto nicht positiv"
        print(
            f"{pair}: Kauf {buy:,.2f} -> Verkauf {sell:,.2f} | "
            f"brutto {gross:+.1f} bps | netto {net_bps:+.1f} bps "
            f"({net_usdc:+.2f} USDC je 1.000 USDC Nominal) | {verdict}"
        )

    dd = max_drawdown(DEMO_EQUITY_CURVE)
    switch = KillSwitch(max_drawdown_pct=10.0)
    for equity in DEMO_EQUITY_CURVE:
        switch.update(equity)
    print(f"\nDemo-Equity-Kurve: {DEMO_EQUITY_CURVE}")
    print(f"Max. Drawdown: {dd * 100:.2f} % | Kill-Switch (Limit 10 %): "
          f"{'AUSGELÖST: ' + str(switch.reason) if switch.triggered else 'nicht ausgelöst'}")


def fetch_public_ticker_skeleton(pair: str) -> dict:
    """SKELETON — wird standardmäßig nicht aufgerufen.

    Hier könnte später, nach Prüfung der Nutzungsbedingungen,
    ein öffentlicher, key-freier Endpunkt (nur Lesen, Rate-Limits beachten)
    angebunden werden. Bewusst nicht implementiert: kein Netz, keine Keys,
    keine Orders in diesem MVP.
    """
    raise NotImplementedError(
        f"Öffentliche Datenanbindung für {pair} ist nur ein Skeleton "
        "und erfordert vorherige Prüfung der API-Bedingungen und Rate-Limits."
    )


if __name__ == "__main__":
    run_demo()
