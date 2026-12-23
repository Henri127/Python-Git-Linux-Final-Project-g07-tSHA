import pandas as pd
import pytest

from metrics import (
    align_prices,
    annualized_volatility,
    base_100,
    daily_returns,
    max_drawdown,
    total_return,
)


def make_prices(values, start="2026-01-01"):
    index = pd.bdate_range(start=start, periods=len(values))
    return pd.Series(values, index=index, dtype=float)


def test_align_prices_keeps_only_common_dates():
    a = make_prices([10, 11, 12, 13])
    b = make_prices([20, 21, 22, 23]).drop(make_prices([20, 21, 22, 23]).index[1])
    frame = align_prices({"A": a, "B": b})
    assert len(frame) == 3
    assert not frame.isna().any().any()


def test_base_100_starts_at_100():
    prices = pd.DataFrame({"A": [50.0, 55.0, 40.0]})
    result = base_100(prices)
    assert result["A"].iloc[0] == pytest.approx(100)
    assert result["A"].iloc[2] == pytest.approx(80)


def test_daily_returns_and_total_return():
    prices = make_prices([100, 110, 99])
    rets = daily_returns(pd.DataFrame({"A": prices}))["A"]
    assert rets.iloc[0] == pytest.approx(0.10)
    assert rets.iloc[1] == pytest.approx(-0.10)
    assert total_return(prices) == pytest.approx(-0.01)


def test_max_drawdown_finds_peak_and_trough():
    prices = make_prices([100, 120, 90, 110, 130])
    mdd = max_drawdown(prices)
    assert mdd["value"] == pytest.approx(90 / 120 - 1)
    assert mdd["peak_date"] == prices.index[1]
    assert mdd["trough_date"] == prices.index[2]


def test_max_drawdown_zero_when_always_rising():
    prices = make_prices([1, 2, 3, 4])
    assert max_drawdown(prices)["value"] == pytest.approx(0)


def test_annualized_volatility_of_constant_returns_is_zero():
    rets = pd.Series([0.01, 0.01, 0.01, 0.01])
    assert annualized_volatility(rets) == pytest.approx(0)


def test_annualized_volatility_scales_with_sqrt_252():
    rets = pd.Series([0.01, -0.01, 0.02, -0.02])
    expected = rets.std(ddof=1) * (252 ** 0.5)
    assert annualized_volatility(rets) == pytest.approx(expected)
