import json
from pathlib import Path

from analytics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
)
from providers.yahoo_provider import YAHOO_SYMBOLS, fetch_yahoo_prices

DATA_DIR = Path("data/sample")

LOOKBACK_LABEL = "1 month"
INTERVAL_LABEL = "Daily"


def load_instruments():
    with open(DATA_DIR / "instruments.json", encoding="utf-8") as file:
        return json.load(file)


def build_market_snapshot():
    config = load_instruments()
    benchmark_cfg = config["benchmark"]
    instruments_cfg = config.get("instruments", [config.get("instrument")])

    bench_symbol = YAHOO_SYMBOLS.get(benchmark_cfg["ticker"], benchmark_cfg["ticker"])
    raw_benchmark_prices = fetch_yahoo_prices(bench_symbol, benchmark_cfg["ticker"])

    results = []

    for inst_cfg in instruments_cfg:
        inst_symbol = YAHOO_SYMBOLS.get(inst_cfg["ticker"], inst_cfg["ticker"])
        raw_inst_prices = fetch_yahoo_prices(inst_symbol, inst_cfg["ticker"])

        aligned_inst, aligned_bench = align_series(raw_inst_prices, raw_benchmark_prices)

        inst_return = calculate_period_return(aligned_inst)
        bench_return = calculate_period_return(aligned_bench)
        rel_perf = calculate_relative_performance(inst_return, bench_return)

        results.append(
            {
                "ticker": inst_cfg["ticker"],
                "name": inst_cfg["name"],
                "return": inst_return,
                "relative_performance": rel_perf,
                "base_100": calculate_base_100(aligned_inst),
            }
        )

    bench_return_global = calculate_period_return(aligned_bench)

    return {
        "provider": "Yahoo Finance",
        "lookback": LOOKBACK_LABEL,
        "interval": INTERVAL_LABEL,
        "benchmark": {
            "ticker": benchmark_cfg["ticker"],
            "name": benchmark_cfg["name"],
            "return": bench_return_global,
        },
        "instruments": results,
    }


def print_market_snapshot(snapshot):
    benchmark = snapshot["benchmark"]

    print("=== MarketPulse ===")
    print()
    print("Provider")
    print(snapshot["provider"])
    print()
    print("Market configuration")
    print(f"Benchmark  : {benchmark['ticker']} - {benchmark['name']}")
    print(f"Period     : {snapshot['lookback']}")
    print(f"Interval   : {snapshot['interval']}")
    print()
    print(f"Benchmark return ({benchmark['ticker']}) : {benchmark['return']:.2f}%")
    print()
    print("=" * 50)
    print("PERFORMANCES DES INSTRUMENTS")
    print("=" * 50)

    for inst in snapshot["instruments"]:
        base_100 = inst["base_100"]
        print(f"\n {inst['ticker']} - {inst['name']}")
        print(f"   • Common observations : {len(base_100)}")
        # FIX : Ajout de [0] pour cibler le 1er élément de la liste
        print(f"   • Dates               : {base_100[0]['date']} -> {base_100[-1]['date']}")
        print(f"   • Return              : {inst['return']:.2f}%")
        print(
            f"   • Relative vs {benchmark['ticker']} :"
            f" {inst['relative_performance']:+.2f} percentage points"
        )
        # FIX : Ajout de [0] pour cibler la 1re valeur de la liste
        print(
            f"   • Base 100            : {base_100[0]['value']:.2f} -> {base_100[-1]['value']:.2f}"
        )

    print("\n" + "=" * 50)


def main():
    snapshot = build_market_snapshot()
    print_market_snapshot(snapshot)


if __name__ == "__main__":
    main()
