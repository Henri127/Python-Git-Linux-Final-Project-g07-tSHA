"""Calculs financiers pour MarketPulse (étape 4).

Toutes les fonctions reçoivent des prix de clôture indexés par date
(pd.Series ou pd.DataFrame, une colonne par série) et ne font aucun appel réseau.
"""

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def align_prices(series_by_name: dict[str, pd.Series]) -> pd.DataFrame:
    """Aligne plusieurs séries sur les dates communes (intersection, sans NaN)."""
    frame = pd.DataFrame(series_by_name).sort_index()
    return frame.dropna(how="any")


def base_100(prices: pd.DataFrame) -> pd.DataFrame:
    """Ramène chaque série à 100 à la première date."""
    return prices / prices.iloc[0] * 100


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Rendements quotidiens simples : P_t / P_(t-1) - 1."""
    return prices.pct_change().dropna(how="all")


def total_return(prices: pd.Series) -> float:
    """Rendement total sur la période, en fraction (0.12 = +12 %)."""
    return float(prices.iloc[-1] / prices.iloc[0] - 1)


def annualized_volatility(returns: pd.Series) -> float:
    """Écart-type des rendements quotidiens annualisé (x sqrt(252))."""
    return float(returns.std(ddof=1) * np.sqrt(TRADING_DAYS))


def drawdown_series(prices: pd.Series) -> pd.Series:
    """Drawdown à chaque date : P_t / plus haut précédent - 1 (valeurs <= 0)."""
    return prices / prices.cummax() - 1


def max_drawdown(prices: pd.Series) -> dict:
    """Pire baisse depuis un plus haut, avec les dates du plus haut et du creux."""
    dd = drawdown_series(prices)
    trough_date = dd.idxmin()
    peak_date = prices.loc[:trough_date].idxmax()
    return {
        "value": float(dd.min()),
        "peak_date": peak_date,
        "trough_date": trough_date,
    }


def sharpe_ratio(returns: pd.Series, risk_free_daily: float = 0.0) -> float:
    """Ratio de Sharpe annualisé (taux sans risque constant, 0 par défaut)."""
    excess = returns - risk_free_daily
    vol = excess.std(ddof=1)
    if vol == 0 or np.isnan(vol):
        return float("nan")
    return float(excess.mean() / vol * np.sqrt(TRADING_DAYS))


def summary_metrics(prices: pd.Series) -> dict:
    """Ensemble des indicateurs affichés pour une série."""
    returns = prices.pct_change().dropna()
    mdd = max_drawdown(prices)
    return {
        "observations": int(prices.count()),
        "first_date": prices.index[0],
        "last_date": prices.index[-1],
        "first_price": float(prices.iloc[0]),
        "last_price": float(prices.iloc[-1]),
        "total_return": total_return(prices),
        "annualized_volatility": annualized_volatility(returns),
        "max_drawdown": mdd["value"],
        "max_drawdown_peak": mdd["peak_date"],
        "max_drawdown_trough": mdd["trough_date"],
        "best_day": float(returns.max()),
        "worst_day": float(returns.min()),
        "sharpe": sharpe_ratio(returns),
    }
