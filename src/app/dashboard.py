"""Dashboard MarketPulse : une série seule (3 choix) ou toutes ensemble (1 choix)."""

import json
from pathlib import Path

import pandas as pd
from src.app.charts import (
    combined_base100_figure,
    drawdown_figure,
    kpi_cards,
    metrics_table,
    returns_figure,
    separate_prices_figure,
)
from dash import Dash, Input, Output, dcc, html

from src.analytics import summary_metrics
from src.providers.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices

DATA_DIR = Path("data/sample")
ALL = "ALL"


def load_config():
    with open(DATA_DIR / "instruments.json", encoding="utf-8") as file:
        config = json.load(file)
    instruments = config["instruments"]
    benchmark = config["benchmark"]
    names = {benchmark["ticker"]: benchmark["name"]}
    names.update({inst["ticker"]: inst["name"] for inst in instruments})
    tickers = [benchmark["ticker"]] + [inst["ticker"] for inst in instruments]
    return tickers, names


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


TICKERS, NAMES = load_config()
CLOSES, LOAD_ERRORS = load_closes(TICKERS, period="1y")

OPTIONS = [{"label": "Toutes ensemble", "value": ALL}]
OPTIONS += [{"label": f"{NAMES[t]} seul ({t})", "value": t} for t in TICKERS]

app = Dash(__name__)
app.title = "MarketPulse"
app.layout = html.Div(
    [
        html.Div(
            [
                html.H1("MarketPulse : performance vs CAC 40"),
                html.P("Période : 1 an · fréquence quotidienne · source : Yahoo Finance"),
            ],
            className="app-header",
        ),
        html.Div(
            [
                html.Label("Affichage"),
                dcc.Dropdown(id="selection", options=OPTIONS, value=ALL, clearable=False),
            ],
            className="controls",
        ),
        html.Div(id="error-box"),
        html.Div(id="metrics"),
        html.Div(dcc.Graph(id="main-graph", config={"displayModeBar": False}), className="panel"),
        html.Div(
            dcc.Graph(id="separate-graph", config={"displayModeBar": False}), className="panel"
        ),
        html.Div(
            dcc.Graph(id="returns-graph", config={"displayModeBar": False}), className="panel"
        ),
        html.Div(
            dcc.Graph(id="drawdown-graph", config={"displayModeBar": False}), className="panel"
        ),
    ],
    className="app",
)


def _error_message() -> html.Div:
    lines = [f"Données indisponibles pour {t} : {msg}" for t, msg in LOAD_ERRORS.items()]
    if CLOSES.empty:
        lines.append("Aucune série n'a pu être chargée. Vérifiez la connexion à Yahoo Finance.")
    return html.Div([html.P(line) for line in lines], className="error")


@app.callback(
    Output("error-box", "children"),
    Output("metrics", "children"),
    Output("main-graph", "figure"),
    Output("separate-graph", "figure"),
    Output("returns-graph", "figure"),
    Output("drawdown-graph", "figure"),
    Input("selection", "value"),
)
def update(selection):
    loaded = list(CLOSES.columns)
    if not loaded or (selection != ALL and selection not in loaded):
        empty = {}
        return (
            _error_message(),
            html.P("Aucune donnée à afficher pour ce choix."),
            empty,
            empty,
            empty,
            empty,
        )

    chosen = loaded if selection == ALL else [selection]
    closes = CLOSES[chosen]
    metrics = {NAMES[t]: summary_metrics(closes[t]) for t in chosen}

    # Vue ensemble : base 100 + cours séparés. Vue seule : base 100 de la série choisie.
    main_fig = combined_base100_figure(closes, NAMES)
    separate_fig = separate_prices_figure(closes, NAMES) if selection == ALL else {}
    returns_fig = returns_figure(CLOSES, NAMES, chosen)
    dd_fig = drawdown_figure(CLOSES, NAMES, chosen)

    errors = _error_message() if LOAD_ERRORS else None
    metrics_block = html.Div(
        [kpi_cards(metrics), html.Div(metrics_table(metrics), className="panel")]
    )
    return errors, metrics_block, main_fig, separate_fig, returns_fig, dd_fig


if __name__ == "__main__":
    app.run(debug=False)
