"""Graphiques Plotly et tableau de métriques pour le dashboard MarketPulse."""

import plotly.graph_objects as go
from dash import html
from plotly.subplots import make_subplots

from src.analytics import base_100, daily_returns, drawdown_series

COLORS = {"^FCHI": "#1f4e79", "MC.PA": "#e74c3c", "TTE.PA": "#16a085"}
DEFAULT_COLOR = "#7f8c8d"
GRID = "#e9eef4"


def _color(ticker: str) -> str:
    return COLORS.get(ticker, DEFAULT_COLOR)


def _rgba(hex_color: str, alpha: float) -> str:
    """Convertit #rrggbb en rgba(r, g, b, alpha) pour les zones remplies."""
    value = hex_color.lstrip("#")
    r, g, b = (int(value[i : i + 2], 16) for i in (0, 2, 4))
    return f"rgba({r}, {g}, {b}, {alpha})"


def _layout(fig: go.Figure, title: str, y_title: str) -> go.Figure:
    fig.update_layout(
        title={"text": title, "font": {"size": 16, "color": "#1f4e79"}},
        yaxis_title=y_title,
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#fbfcfe",
        font={"family": "Segoe UI, Roboto, Arial, sans-serif", "color": "#1d2733"},
        hovermode="x unified",
        legend={"orientation": "h", "y": -0.18},
        margin={"l": 60, "r": 20, "t": 60, "b": 60},
    )
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor="#b8c4d0")
    return fig


def combined_base100_figure(closes, names: dict[str, str]) -> go.Figure:
    """Les séries ensemble, ramenées à 100 pour comparer leur évolution relative."""
    normalized = base_100(closes)
    fig = go.Figure()
    for ticker in closes.columns:
        fig.add_trace(
            go.Scatter(
                x=normalized.index,
                y=normalized[ticker],
                mode="lines",
                name=names.get(ticker, ticker),
                line={"color": _color(ticker), "width": 2.2},
            )
        )
    return _layout(fig, "Performance relative (base 100)", "Base 100")


def separate_prices_figure(closes, names: dict[str, str]) -> go.Figure:
    """Une sous-figure par série, avec la même échelle de temps."""
    tickers = list(closes.columns)
    fig = make_subplots(
        rows=len(tickers),
        cols=1,
        shared_xaxes=True,
        subplot_titles=[names.get(t, t) for t in tickers],
    )
    for row, ticker in enumerate(tickers, start=1):
        fig.add_trace(
            go.Scatter(
                x=closes.index,
                y=closes[ticker],
                mode="lines",
                showlegend=False,
                line={"color": _color(ticker), "width": 2},
            ),
            row=row,
            col=1,
        )
    fig.update_layout(
        height=260 * len(tickers),
        template="plotly_white",
        paper_bgcolor="#ffffff",
        plot_bgcolor="#fbfcfe",
        title={"text": "Cours de clôture (séparés)", "font": {"size": 16, "color": "#1f4e79"}},
        margin={"l": 60, "r": 20, "t": 80},
    )
    fig.update_xaxes(gridcolor=GRID)
    fig.update_yaxes(gridcolor=GRID)
    return fig


def returns_figure(closes, names: dict[str, str], tickers: list[str]) -> go.Figure:
    """Rendements quotidiens en %, pour les tickers demandés."""
    rets = daily_returns(closes[tickers]) * 100
    fig = go.Figure()
    for ticker in tickers:
        fig.add_trace(
            go.Bar(
                x=rets.index,
                y=rets[ticker],
                name=names.get(ticker, ticker),
                marker={"color": _color(ticker)},
                opacity=0.85,
            )
        )
    fig.update_layout(barmode="group")
    return _layout(fig, "Rendements quotidiens (%)", "%")


def drawdown_figure(closes, names: dict[str, str], tickers: list[str]) -> go.Figure:
    """Drawdown depuis le plus haut précédent, en %."""
    fig = go.Figure()
    for ticker in tickers:
        dd = drawdown_series(closes[ticker]) * 100
        fig.add_trace(
            go.Scatter(
                x=dd.index,
                y=dd,
                mode="lines",
                fill="tozeroy",
                fillcolor=_rgba(_color(ticker), 0.18),
                name=names.get(ticker, ticker),
                line={"color": _color(ticker), "width": 1.6},
            )
        )
    return _layout(fig, "Drawdown (% sous le plus haut)", "%")


def _fmt_pct(value: float, signed: bool = True) -> str:
    return f"{value * 100:+.2f} %" if signed else f"{value * 100:.2f} %"


def kpi_cards(metrics_by_name: dict[str, dict]) -> html.Div:
    """Une rangée de cartes KPI par série : rendement, volatilité, drawdown, Sharpe."""
    groups = []
    for name, m in metrics_by_name.items():
        total = m["total_return"]
        cards = [
            html.Div(
                [
                    html.Div("Rendement total", className="kpi-title"),
                    html.Div(
                        _fmt_pct(total), className="kpi-value " + ("pos" if total >= 0 else "neg")
                    ),
                ],
                className="kpi-card",
                style={"borderTopColor": "#15803d" if total >= 0 else "#b91c1c"},
            ),
            html.Div(
                [
                    html.Div("Volatilité annualisée", className="kpi-title"),
                    html.Div(
                        _fmt_pct(m["annualized_volatility"], signed=False), className="kpi-value"
                    ),
                ],
                className="kpi-card",
                style={"borderTopColor": "#f39c12"},
            ),
            html.Div(
                [
                    html.Div("Max drawdown", className="kpi-title"),
                    html.Div(_fmt_pct(m["max_drawdown"]), className="kpi-value neg"),
                ],
                className="kpi-card",
                style={"borderTopColor": "#e74c3c"},
            ),
            html.Div(
                [
                    html.Div("Ratio de Sharpe (rf = 0)", className="kpi-title"),
                    html.Div(f"{m['sharpe']:.2f}", className="kpi-value"),
                ],
                className="kpi-card",
                style={"borderTopColor": "#8e44ad"},
            ),
        ]
        groups.append(
            html.Div([html.H3(name), html.Div(cards, className="kpi-grid")], className="kpi-group")
        )
    return html.Div(groups)


def metrics_table(metrics_by_name: dict[str, dict]) -> html.Table:
    """Tableau comparatif des indicateurs, une colonne par série."""
    rows = [
        ("Observations", lambda m: str(m["observations"])),
        ("Période", lambda m: f"{m['first_date']:%d/%m/%Y} → {m['last_date']:%d/%m/%Y}"),
        ("Rendement total", lambda m: _fmt_pct(m["total_return"])),
        ("Volatilité annualisée", lambda m: _fmt_pct(m["annualized_volatility"], signed=False)),
        ("Max drawdown", lambda m: _fmt_pct(m["max_drawdown"])),
        (
            "Pic → creux",
            lambda m: f"{m['max_drawdown_peak']:%d/%m/%Y} → {m['max_drawdown_trough']:%d/%m/%Y}",
        ),
        ("Meilleur jour", lambda m: _fmt_pct(m["best_day"])),
        ("Pire jour", lambda m: _fmt_pct(m["worst_day"])),
        ("Ratio de Sharpe (rf = 0)", lambda m: f"{m['sharpe']:.2f}"),
    ]
    header = html.Tr([html.Th("Indicateur")] + [html.Th(n) for n in metrics_by_name])
    body = [
        html.Tr([html.Td(label)] + [html.Td(fn(m)) for m in metrics_by_name.values()])
        for label, fn in rows
    ]
    return html.Table([html.Thead(header), html.Tbody(body)], className="metrics-table")
