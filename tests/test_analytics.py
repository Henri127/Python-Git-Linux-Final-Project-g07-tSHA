import pytest

from analytics import (
    align_three_series,
    calculate_base_100,
    calculate_best_worst_daily_return,
    calculate_beta,
    calculate_covariance,
    calculate_max_drawdown,
    calculate_period_return,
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


def test_align_three_series_missing_dates():
    """Vérifie que l'alignement de 3 séries ne conserve que les dates communes aux 3."""
    s1 = [
        {"date": "2026-01-01", "close": 100.0},
        {"date": "2026-01-02", "close": 102.0},
        {"date": "2026-01-03", "close": 105.0},
    ]
    s2 = [
        {"date": "2026-01-02", "close": 50.0},
        {"date": "2026-01-03", "close": 51.0},
        {"date": "2026-01-04", "close": 52.0},
    ]
    s3 = [
        {"date": "2026-01-01", "close": 10.0},
        {"date": "2026-01-02", "close": 11.0},
        {"date": "2026-01-04", "close": 12.0},
    ]

    res1, res2, res3 = align_three_series(s1, s2, s3)

    assert len(res1) == 1
    assert len(res2) == 1
    assert len(res3) == 1
    assert res1[0]["date"] == "2026-01-02"
    assert res2[0]["date"] == "2026-01-02"
    assert res3[0]["date"] == "2026-01-02"


def test_calculate_base_100():
    """Vérifie le calcul de l'indice Base 100 à partir d'une liste de dicts."""
    prices = [
        {"date": "2026-01-01", "ticker": "AAPL", "close": 200.0},
        {"date": "2026-01-02", "ticker": "AAPL", "close": 210.0},
        {"date": "2026-01-03", "ticker": "AAPL", "close": 190.0},
        {"date": "2026-01-04", "ticker": "AAPL", "close": 220.0},
    ]
    base_100 = calculate_base_100(prices)

    assert len(base_100) == 4
    assert pytest.approx(base_100[0]["value"]) == 100.0
    assert pytest.approx(base_100[1]["value"]) == 105.0
    assert pytest.approx(base_100[2]["value"]) == 95.0
    assert pytest.approx(base_100[3]["value"]) == 110.0


def test_calculate_base_100_empty():
    """Vérifie le comportement avec une liste vide."""
    assert calculate_base_100([]) == []


def test_calculate_period_return():
    """Vérifie le calcul du rendement total sur une période."""
    prices = [
        {"date": "2026-01-01", "close": 100.0},
        {"date": "2026-01-02", "close": 105.0},
        {"date": "2026-01-03", "close": 110.0},
    ]
    period_return = calculate_period_return(prices)

    # (110 / 100 - 1) * 100 = 10.0%
    assert pytest.approx(period_return) == 10.0


def test_calculate_period_return_insufficient_data():
    """Vérifie la gestion des listes vides ou avec un seul élément."""
    assert calculate_period_return([]) == 0.0
    assert calculate_period_return([{"date": "2026-01-01", "close": 100.0}]) == 0.0
