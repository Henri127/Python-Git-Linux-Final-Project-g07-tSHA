"""Chargement des prix de clôture pour le dashboard (1 an, quotidien).

Utilise le provider Yahoo Finance de l'équipe (src/providers/yahoo_provider.py).
Chaque série qui échoue est signalée, les autres restent utilisables.
"""

import pandas as pd

from providers.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices


def load_closes(tickers: list[str], period: str = "1y") -> tuple[pd.DataFrame, dict[str, str]]:
    """Retourne (DataFrame des clôtures par ticker, dict des erreurs par ticker)."""
    series: dict[str, pd.Series] = {}
    errors: dict[str, str] = {}

    for ticker in tickers:
        symbol = YAHOO_SYMBOLS.get(ticker, ticker)
        try:
            rows = fetch_yahoo_prices(symbol, ticker, period=period)
        except ValueError as exc:
            errors[ticker] = str(exc)
            continue
        frame = pd.DataFrame(rows)
        frame["date"] = pd.to_datetime(frame["date"])
        series[ticker] = frame.set_index("date")["close"].astype(float).sort_index()

    if not series:
        return pd.DataFrame(), errors

    # Intersection des dates : toutes les séries sur le même calendrier.
    closes = pd.DataFrame(series).dropna(how="any")
    return closes, errors
