import pytest

from src.analytics import (
    calculate_best_worst_daily_return,
    calculate_beta,
    calculate_covariance,
    calculate_max_drawdown,
    calculate_sharpe,
    calculate_var_95,
    calculate_volatility,
    calculate_win_rate,
)


@pytest.fixture
def sample_daily_returns():
    return [
        {"date": "2026-01-02", "ticker": "MC.PA", "return": 0.01},
        {"date": "2026-01-03", "ticker": "MC.PA", "return": -0.02},
        {"date": "2026-01-04", "ticker": "MC.PA", "return": 0.03},
        {"date": "2026-01-05", "ticker": "MC.PA", "return": -0.01},
    ]


@pytest.fixture
def sample_benchmark_daily_returns():
    return [
        {"date": "2026-01-02", "ticker": "^FCHI", "return": 0.005},
        {"date": "2026-01-03", "ticker": "^FCHI", "return": -0.01},
        {"date": "2026-01-04", "ticker": "^FCHI", "return": 0.015},
        {"date": "2026-01-05", "ticker": "^FCHI", "return": 0.00},
    ]


# --- Tests calculate_best_worst_daily_return ---
def test_calculate_best_worst_daily_return_empty():
    best, worst = calculate_best_worst_daily_return([])
    assert best is None
    assert worst is None


# --- Tests calculate_max_drawdown ---
def test_calculate_max_drawdown():
    prices = [
        {"date": "2026-01-01", "close": 100.0},
        {"date": "2026-01-02", "close": 120.0},  # Sommet (Peak)
        {"date": "2026-01-03", "close": 90.0},  # Chute de 120 à 90 = -25%
        {"date": "2026-01-04", "close": 110.0},
    ]
    mdd = calculate_max_drawdown(prices)
    assert pytest.approx(mdd, 0.01) == -25.0


def test_calculate_max_drawdown_empty():
    assert calculate_max_drawdown([]) == 0.0


# --- Tests calculate_volatility ---
def test_calculate_volatility(sample_daily_returns):
    vol = calculate_volatility(sample_daily_returns)
    assert vol > 0.0


def test_calculate_volatility_insufficient_data():
    assert calculate_volatility([]) == 0.0
    assert calculate_volatility([{"date": "2026-01-02", "ticker": "MC.PA", "return": 0.01}]) == 0.0


# --- Tests calculate_sharpe ---
def test_calculate_sharpe(sample_daily_returns):
    sharpe = calculate_sharpe(sample_daily_returns, risk_free_rate=0.02)
    assert sharpe is not None
    assert isinstance(sharpe, float)


def test_calculate_sharpe_insufficient_data():
    assert calculate_sharpe([{"date": "2026-01-02", "return": 0.01}]) is None


# --- Tests calculate_covariance / correlation ---
def test_calculate_covariance(sample_daily_returns, sample_benchmark_daily_returns):
    corr = calculate_covariance(sample_daily_returns, sample_benchmark_daily_returns)
    assert corr is not None
    assert -1.0 <= corr <= 1.0


def test_calculate_covariance_length_mismatch(sample_daily_returns):
    short_bench = [{"date": "2026-01-02", "return": 0.01}]
    assert calculate_covariance(sample_daily_returns, short_bench) is None


# --- Tests calculate_beta ---
def test_calculate_beta(sample_daily_returns, sample_benchmark_daily_returns):
    beta = calculate_beta(sample_daily_returns, sample_benchmark_daily_returns)
    assert beta is not None
    assert isinstance(beta, float)


def test_calculate_beta_zero_variance(sample_daily_returns):
    flat_bench = [
        {"date": "2026-01-02", "return": 0.01},
        {"date": "2026-01-03", "return": 0.01},
        {"date": "2026-01-04", "return": 0.01},
        {"date": "2026-01-05", "return": 0.01},
    ]
    assert calculate_beta(sample_daily_returns, flat_bench) is None


# --- Tests calculate_win_rate ---
def test_calculate_win_rate(sample_daily_returns, sample_benchmark_daily_returns):
    # J1: 0.01 > 0.005 (Gagné)
    # J2: -0.02 < -0.01 (Perdu)
    # J3: 0.03 > 0.015 (Gagné)
    # J4: -0.01 < 0.00 (Perdu)
    # Win rate = 2/4 = 50.0%
    win_rate = calculate_win_rate(sample_daily_returns, sample_benchmark_daily_returns)
    assert win_rate == 50.0


# --- Tests calculate_var_95 ---
def test_calculate_var_95(sample_daily_returns):
    var_95 = calculate_var_95(sample_daily_returns)
    assert var_95 is not None
    assert isinstance(var_95, float)


def test_calculate_var_95_empty():
    assert calculate_var_95([]) is None
