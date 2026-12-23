import numpy as np
import pandas as pd

def index_by_date(prices):
    return {row["date"]: row for row in prices}
 
 
def align_series(instrument_prices, benchmark_prices):
    instrument_by_date = index_by_date(instrument_prices)
    benchmark_by_date = index_by_date(benchmark_prices)
 
    common_dates = sorted(set(instrument_by_date) & set(benchmark_by_date))
 
    aligned_instrument = [instrument_by_date[date] for date in common_dates]
 
    aligned_benchmark = [benchmark_by_date[date] for date in common_dates]
 
    return aligned_instrument, aligned_benchmark
 
 
def calculate_period_return(prices):
    first_close = float(prices[0]["close"])
    last_close = float(prices[-1]["close"])
 
    return (last_close / first_close - 1) * 100
 
 
def calculate_relative_performance(
    instrument_return,
    benchmark_return,
):
    return instrument_return - benchmark_return
 
 
def calculate_base_100(prices):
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
def calculate_spread_pp(instrument_prices, benchmark_prices):
    instrument_return = calculate_period_return(instrument_prices)
    benchmark_return = calculate_period_return(benchmark_prices)
    return calculate_relative_performance(instrument_return, benchmark_return)


def calculate_daily_spread_pp(instrument_returns, benchmark_returns):
    if len(instrument_returns) != len(benchmark_returns):
        raise ValueError("Return series must have the same length; align them first.")

    spread_series = []
    for instrument_row, benchmark_row in zip(instrument_returns, benchmark_returns):

        spread_series.append(
            {
                "date": instrument_row["date"],
                "ticker": instrument_row["ticker"],
                "spread_pp": (float(instrument_row["return"]) - float(benchmark_row["return"])) * 100,
            }
        )
    return spread_series


def build_metrics_rows(
    instruments_prices,
    benchmark_prices,
    benchmark_label,
    risk_free_rate,
):
    bench_daily = calculate_daily_returns(benchmark_prices)
    rows = []

    for ticker, prices in instruments_prices.items():
        if len(instruments_prices) < 2:
            continue

        inst_daily = calculate_daily_returns(instruments_prices)
        aligned_bench_daily = calculate_daily_returns(benchmark_prices)

        total_return_pct = calculate_period_return(instruments_prices)
        bench_return_pct = calculate_period_return(benchmark_prices)
        spread_pp = calculate_relative_performance(total_return_pct, bench_return_pct)

        best_day, worst_day = calculate_best_worst_daily_return(inst_daily)

        rows.append(
            {
                "ticker": ticker,
                "total_return_pct": round(total_return_pct, 2),
                f"spread_vs_{benchmark_label.lower().replace(' ', '_')}_pp": round(spread_pp, 2),
                "volatility_pct": round(calculate_volatility(inst_daily), 2),
                "max_drawdown_pct": round(calculate_max_drawdown(instruments_prices), 2),
                "best_day_pct": round(best_day["return"] * 100, 2) if best_day else None,
                "worst_day_pct": round(worst_day["return"] * 100, 2) if worst_day else None,
                "sharpe": round(calculate_sharpe(inst_daily, risk_free_rate), 2)
                if calculate_sharpe(inst_daily, risk_free_rate) is not None
                else None,
                "win_rate_pct": round(calculate_win_rate(inst_daily, aligned_bench_daily), 2)
                if calculate_win_rate(inst_daily, aligned_bench_daily) is not None
                else None,
            }
        )

    return rows