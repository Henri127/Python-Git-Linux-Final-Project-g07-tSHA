from unittest.mock import MagicMock, patch

import pandas as pd
import pytest

from providers.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices


def test_yahoo_symbols_dict():
    """Vérifie que le dictionnaire de correspondances contient les clés attendues."""
    assert "CAC40" in YAHOO_SYMBOLS
    assert YAHOO_SYMBOLS["CAC40"] == "^FCHI"
    assert YAHOO_SYMBOLS["LVMH"] == "MC.PA"
    assert YAHOO_SYMBOLS["TOTAL"] == "TTE.PA"


@patch("providers.yahoo_provider.yf.Ticker")
def test_fetch_yahoo_prices_success(mock_ticker):
    """Vérifie le bon formatage des données retournées lorsqu'il y a de l'historique."""

    mock_data = pd.DataFrame(
        {
            "Open": [100.0, 102.0],
            "High": [105.0, 106.0],
            "Low": [99.0, 101.0],
            "Close": [104.0, 105.5],
            "Volume": [1000, 1200],
        },
        index=pd.date_range("2026-12-01", periods=2, freq="D"),
    )

    mock_instance = MagicMock()
    mock_instance.history.return_value = mock_data
    mock_ticker.return_value = mock_instance

    results = fetch_yahoo_prices(
        symbol="MC.PA", canonical_ticker="LVMH", period="1mo", interval="1d"
    )

    assert len(results) == 2
    assert results[0]["ticker"] == "LVMH"
    assert results[0]["date"] == "2026-12-01"
    assert results[0]["open"] == 100.0
    assert results[0]["close"] == 104.0
    assert results[0]["volume"] == 1000
    assert isinstance(results[0]["volume"], int)


@patch("providers.yahoo_provider.yf.Ticker")
def test_fetch_yahoo_prices_empty_raises_error(mock_ticker):
    """Vérifie qu'une exception ValueError est levée quand aucune donnée n'est retournée."""

    mock_instance = MagicMock()
    mock_instance.history.return_value = pd.DataFrame()
    mock_ticker.return_value = mock_instance

    with pytest.raises(ValueError, match="No Yahoo Finance data returned for UNKNOWN"):
        fetch_yahoo_prices(symbol="UNKNOWN", canonical_ticker="UNKNOWN")


@patch("providers.yahoo_provider.yf.Ticker")
def test_fetch_yahoo_prices_invalid_period_raises_error(mock_ticker):
    with pytest.raises(ValueError, match="Unsupported period"):
        fetch_yahoo_prices(
            symbol="MC.PA",
            canonical_ticker="LVMH",
            period="invalid",
        )

    mock_ticker.assert_not_called()


@patch("providers.yahoo_provider.yf.Ticker")
def test_fetch_yahoo_prices_custom_end_date_and_dynamic_period(mock_ticker):
    mock_data = pd.DataFrame(
        {
            "Open": [100.0],
            "High": [105.0],
            "Low": [99.0],
            "Close": [104.0],
            "Volume": [1000],
        },
        index=pd.date_range("2025-07-01", periods=1, freq="D"),
    )

    mock_instance = MagicMock()
    mock_instance.history.return_value = mock_data
    mock_ticker.return_value = mock_instance

    results = fetch_yahoo_prices(
        symbol="MC.PA",
        canonical_ticker="LVMH",
        end_date="2026-01-01",
        period="6mo",
        interval="1d",
    )

    assert len(results) == 1
    mock_instance.history.assert_called_once_with(
        start="2025-07-01",
        end="2026-01-01",
        interval="1d",
        auto_adjust=False,
    )
