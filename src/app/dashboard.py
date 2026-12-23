"""Dashboard MarketPulse : uniquement les fonctions de analytics.py (aucune fonction ajoutée)."""

import json
import math
from pathlib import Path

import plotly.graph_objects as go
from dash import Dash, dcc, html

from src.analytics import (
    align_three_series,
    calculate_base_100,
    calculate_beta,
    calculate_covariance,
    calculate_daily_returns,
    calculate_max_drawdown,
    calculate_period_return,
    calculate_relative_performance,
    calculate_sharpe,
    calculate_var_95,
    calculate_volatility,
    calculate_win_rate,
)
from src.providers.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices

DATA_DIR = Path("data/sample")
COLORS = {"^FCHI": "#1f4e79", "MC.PA": "#e74c3c", "TTE.PA": "#16a085"}

with open(DATA_DIR / "instruments.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

BENCH = CONFIG["benchmark"]["ticker"]
INSTRUMENTS = CONFIG["instruments"]
T1 = INSTRUMENTS[0]["ticker"]
T2 = INSTRUMENTS[1]["ticker"]
NAMES = {BENCH: CONFIG["benchmark"]["name"]}
NAMES.update({inst["ticker"]: inst["name"] for inst in INSTRUMENTS})


def load_rows(tickers):
    """Lignes de prix par ticker (format du provider) et erreurs éventuelles."""
    rows, errors = {}, {}
    for ticker in tickers:
        try:
            prices = fetch_yahoo_prices(
                YAHOO_SYMBOLS.get(ticker, ticker), ticker, period="1y"
            )
        except ValueError as exc:
            errors[ticker] = str(exc)
        else:
            # On retire les jours sans cours valide (NaN, zéro ou négatif).
            rows[ticker] = [
                r
                for r in prices
                if math.isfinite(float(r["close"])) and float(r["close"]) > 0
            ]
    return rows, errors


ROWS, LOAD_ERRORS = load_rows([BENCH, T1, T2])


def error_box():
    lines = [f"Données indisponibles pour {t} : {msg}" for t, msg in LOAD_ERRORS.items()]
    return html.Div([html.P(line) for line in lines], className="error")


def fmt(value):
    if value is None:
        return "n/a"
    return f"{float(value):.2f}"


def build_content():
    if LOAD_ERRORS:
        return error_box(), html.Div(), []

    # Séries alignées sur les dates communes aux trois tickers.
    aligned_1, aligned_2, aligned_bench = align_three_series(ROWS[T1], ROWS[T2], ROWS[BENCH])
    series = {T1: aligned_1, T2: aligned_2, BENCH: aligned_bench}

    base = {t: calculate_base_100(s) for t, s in series.items()}
    daily = {t: calculate_daily_returns(s) for t, s in series.items()}
    ret = {t: calculate_period_return(s) for t, s in series.items()}

    labels = [
        ("Rendement total (%)", lambda t: fmt(ret[t])),
        (
            "Écart vs CAC 40 (pp)",
            lambda t: (
                "—" if t == BENCH else fmt(calculate_relative_performance(ret[t], ret[BENCH]))
            ),
        ),
        ("Volatilité annualisée (%)", lambda t: fmt(calculate_volatility(daily[t]))),
        ("Max drawdown (%)", lambda t: fmt(calculate_max_drawdown(series[t]))),
        ("VaR 95 (%)", lambda t: fmt(calculate_var_95(daily[t]))),
        ("Ratio de Sharpe (x100, rf 2 %)", lambda t: fmt(calculate_sharpe(daily[t]))),
        ("Bêta vs CAC 40", lambda t: fmt(calculate_beta(daily[t], daily[BENCH]))),
        (
            "Corrélation vs CAC 40",
            lambda t: fmt(calculate_covariance(daily[t], daily[BENCH])),
        ),
        (
            "Jours au-dessus du CAC 40 (%)",
            lambda t: fmt(calculate_win_rate(daily[t], daily[BENCH])),
        ),
    ]
    tickers = [T1, T2, BENCH]
    table = html.Table(
        [
            html.Thead(html.Tr([html.Th("Indicateur")] + [html.Th(NAMES[t]) for t in tickers])),
            html.Tbody(
                [
                    html.Tr([html.Td(label)] + [html.Td(f(t)) for t in tickers])
                    for label, f in labels
                ]
            ),
        ],
        className="metrics-table",
    )

    def figure(title, y_title, traces, kind="line"):
        fig = go.Figure()
        for ticker, xs, ys in traces:
            if kind == "bar":
                fig.add_trace(go.Bar(x=xs, y=ys, name=NAMES[ticker], marker_color=COLORS[ticker]))
            else:
                fig.add_trace(
                    go.Scatter(x=xs, y=ys, name=NAMES[ticker], line={"color": COLORS[ticker]})
                )
        fig.update_layout(title=title, yaxis_title=y_title, template="plotly_white")
        return fig

    graphs = [
        dcc.Graph(
            figure=figure(
                "Performance relative (base 100)",
                "Base 100",
                [(t, [r["date"] for r in base[t]], [r["value"] for r in base[t]]) for t in tickers],
            )
        ),
        dcc.Graph(
            figure=figure(
                "Cours",
                "Cours (EUR)",
                [
                    (
                        t,
                        [r["date"] for r in series[t]],
                        [float(r["close"]) for r in series[t]],
                    )
                    for t in tickers
                ],
            )
        ),
        dcc.Graph(
            figure=figure(
                "Rendements quotidiens",
                "Rendement (%)",
                [
                    (
                        t,
                        [r["date"] for r in daily[t]],
                        [r["return"] * 100 for r in daily[t]],
                    )
                    for t in tickers
                ],
                kind="bar",
            )
        ),
    ]
    return (
        error_box() if LOAD_ERRORS else html.Div(),
        html.Div(table, className="panel"),
        graphs,
    )


app = Dash(__name__)
app.title = "MarketPulse"

_errors, _metrics, _graphs = build_content()
app.layout = html.Div(
    [
        html.H1("MarketPulse : performance vs CAC 40"),
        html.P("Période : 1 an · fréquence quotidienne · source : Yahoo Finance"),
        _errors,
        _metrics,
        *_graphs,
    ]
)

if __name__ == "__main__":
    app.run(debug=False)
