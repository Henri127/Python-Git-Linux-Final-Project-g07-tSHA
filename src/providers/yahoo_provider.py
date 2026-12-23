import pandas as pd
import yfinance as yf

# dictionnaire qui fait correspondre les isntruments avec leur ticker.
YAHOO_SYMBOLS = {
    "CAC40": "^FCHI",
    "LVMH": "MC.PA",
    "TOTAL": "TTE.PA",
}

PERIOD_OFFSETS = {
    "1d": pd.DateOffset(days=1),
    "5d": pd.DateOffset(days=5),
    "1mo": pd.DateOffset(months=1),
    "3mo": pd.DateOffset(months=3),
    "6mo": pd.DateOffset(months=6),
    "1y": pd.DateOffset(years=1),
    "2y": pd.DateOffset(years=2),
    "5y": pd.DateOffset(years=5),
}


def fetch_yahoo_prices(
    symbol,
    canonical_ticker,
    end_date=None,
    period="1y",
    interval="1d",
):
    if period not in PERIOD_OFFSETS:
        raise ValueError(f"Unsupported period: {period}")

    if end_date is None:
        end_date = pd.Timestamp.today().normalize()

    end = pd.to_datetime(end_date)
    start = end - PERIOD_OFFSETS[period]

    history = yf.Ticker(symbol).history(
        start=start.strftime("%Y-%m-%d"),
        end=end.strftime("%Y-%m-%d"),
        interval=interval,
        auto_adjust=False,
    )

    if history.empty:
        raise ValueError(f"No Yahoo Finance data returned for {symbol}")

    rows = []

    for timestamp, row in history.iterrows():
        raw_volume = row["Volume"]
        volume = int(raw_volume) if pd.notna(raw_volume) else 0

        rows.append(
            {
                "date": timestamp.strftime("%Y-%m-%d"),
                "ticker": canonical_ticker,
                "open": float(row["Open"]),
                "high": float(row["High"]),
                "low": float(row["Low"]),
                "close": float(row["Close"]),
                "volume": volume,
            }
        )

    return rows
