import statistics

import numpy as np


def index_by_date(prices):
    return {row["date"]: row for row in prices}


def align_series(instrument_prices, benchmark_prices):
    instrument_by_date = index_by_date(instrument_prices)
    benchmark_by_date = index_by_date(benchmark_prices)

    common_dates = sorted(set(instrument_by_date) & set(benchmark_by_date))

    aligned_instrument = [instrument_by_date[date] for date in common_dates]

    aligned_benchmark = [benchmark_by_date[date] for date in common_dates]

    return aligned_instrument, aligned_benchmark


def align_three_series(instrument_1_prices, instrument_2_prices, benchmark_prices):
    instrument_1_by_date = index_by_date(instrument_1_prices)
    instrument_2_by_date = index_by_date(instrument_2_prices)
    benchmark_by_date = index_by_date(benchmark_prices)

    common_dates = sorted(
        set(instrument_1_by_date) & set(instrument_2_by_date) & set(benchmark_by_date)
    )

    aligned_instrument_1 = [instrument_1_by_date[date] for date in common_dates]
    aligned_instrument_2 = [instrument_2_by_date[date] for date in common_dates]
    aligned_benchmark = [benchmark_by_date[date] for date in common_dates]

    return aligned_instrument_1, aligned_instrument_2, aligned_benchmark


def calculate_period_return(prices):
    if not prices or len(prices) < 2:
        return 0.0
    first_close = float(prices[0]["close"])
    last_close = float(prices[-1]["close"])

    return (last_close / first_close - 1) * 100


def calculate_relative_performance(
    instrument_return,
    benchmark_return,
):
    return instrument_return - benchmark_return


def calculate_base_100(prices):
    if not prices:
        return []
    first_close = float(prices[0]["close"])
    result = []

    for row in prices:
        result.append(
            {
                "date": row["date"],
                "ticker": row["ticker"],
                "value": float(row["close"]) / first_close * 100,
            }
        )

    return result


def calculate_daily_returns(prices):
    returns = []
    for i in range(1, len(prices)):
        previous_close = float(prices[i - 1]["close"])
        current_close = float(prices[i]["close"])

        daily_return = current_close / previous_close - 1

        returns.append(
            {
                "date": prices[i]["date"],
                "ticker": prices[i]["ticker"],
                "return": daily_return,
            }
        )

    return returns


def calculate_best_worst_daily_return(returns):
    if not returns:
        return None, None

    best_return = returns[0]["return"]
    worst_return = returns[0]["return"]

    for row in returns:
        if row["return"] > best_return:
            best_return = row
        if row["return"] < worst_return:
            worst_return = row

    return best_return, worst_return


def calculate_max_drawdown(prices):
    if not prices:
        return 0.0

    peak = float(prices[0]["close"])
    max_drawdown = 0.0

    for row in prices:
        close = float(row["close"])
        if close > peak:
            peak = close

        drawdown = close / peak - 1

        if drawdown < max_drawdown:
            max_drawdown = drawdown
    return max_drawdown * 100


def calculate_volatility(daily_returns):
    if len(daily_returns) < 2:
        return 0.0

    returns = []
    for row in daily_returns:
        returns.append(row["return"])
    daily_vol = statistics.stdev(returns)

    annualized_vol = daily_vol * np.sqrt(252)

    return annualized_vol * 100


def calculate_sharpe(daily_returns, risk_free_rate=0.02):
    if len(daily_returns) < 2:
        return None

    returns = []
    for row in daily_returns:
        returns.append(row["return"])

    daily_risk_free_rate = (1 + risk_free_rate) ** (1 / 252) - 1

    excess_returns = []
    for daily_return in returns:
        excess_returns.append(daily_return - daily_risk_free_rate)

    average_excess_return = statistics.mean(excess_returns)
    daily_volatility = statistics.stdev(returns)

    if daily_volatility == 0:
        return None

    sharpe = (average_excess_return / daily_volatility) * np.sqrt(252)

    return sharpe * 100


def calculate_covariance(returns_1, returns_2):
    if len(returns_1) != len(returns_2) or len(returns_1) < 2:
        return None
    return_1 = [row["return"] for row in returns_1]
    return_2 = [row["return"] for row in returns_2]
    return np.corrcoef(return_1, return_2)[0, 1]


def calculate_beta(instrument_returns, benchmark_returns):
    if len(instrument_returns) != len(benchmark_returns) or len(instrument_returns) < 2:
        return None

    instrument_values = [row["return"] for row in instrument_returns]
    benchmark_values = [row["return"] for row in benchmark_returns]

    benchmark_variance = np.var(benchmark_values, ddof=1)

    if benchmark_variance == 0:
        return None

    covariance = np.cov(instrument_values, benchmark_values)[0, 1]

    return covariance / benchmark_variance


def calculate_win_rate(instrument_returns, benchmark_returns):
    if len(instrument_returns) != len(benchmark_returns) or not instrument_returns:
        return None

    winning_days = 0

    for i in range(len(instrument_returns)):
        if instrument_returns[i]["return"] > benchmark_returns[i]["return"]:
            winning_days += 1

    return winning_days / len(instrument_returns) * 100


def calculate_var_95(daily_returns):
    if not daily_returns:
        return None

    returns = [row["return"] for row in daily_returns]

    return np.percentile(returns, 5) * 100
