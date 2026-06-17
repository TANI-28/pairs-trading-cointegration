from __future__ import annotations

import argparse
from pathlib import Path
from typing import List

import pandas as pd

from .artifacts import ensure_output_dir, save_backtest_summary, save_cointegration_summary
from .backtest_runner import run_backtest
from .cointegration import engle_granger_gate
from .config import BacktestConfig
from .data_ingest import build_pair_data
from .plotting import plot_prices, plot_spread_and_zscore


def parse_float_list(value: str) -> List[float]:
    return [float(x.strip()) for x in value.split(",") if x.strip()]


def parse_int_list(value: str) -> List[int]:
    return [int(x.strip()) for x in value.split(",") if x.strip()]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pairs Trading Engine with Engle-Granger cointegration gate")
    parser.add_argument("--left", default="MSFT", help="Left ticker")
    parser.add_argument("--right", default="AAPL", help="Right ticker")
    parser.add_argument("--start-date", default="2018-01-01")
    parser.add_argument("--end-date", default="2025-01-01")
    parser.add_argument("--lookback", type=int, default=60)
    parser.add_argument("--entry-z", type=float, default=2.0)
    parser.add_argument("--exit-z", type=float, default=0.5)
    parser.add_argument("--stop-z", type=float, default=3.5)
    parser.add_argument("--adf-pvalue-threshold", type=float, default=0.05)
    parser.add_argument("--commission-bps", type=float, default=5.0)
    parser.add_argument("--slippage-bps", type=float, default=5.0)
    parser.add_argument("--initial-cash", type=float, default=1_000_000.0)
    parser.add_argument("--output-dir", default="outputs")
    parser.add_argument("--run-sweep", action="store_true", help="Run parameter sweep mode")
    parser.add_argument("--sweep-lookbacks", default="40,60,90")
    parser.add_argument("--sweep-entry-z", default="1.5,2.0,2.5")
    parser.add_argument("--sweep-exit-z", default="0.25,0.5,0.75")
    parser.add_argument("--sweep-stop-z", default="3.0,3.5,4.0")
    return parser.parse_args()


def run_single(config: BacktestConfig, args: argparse.Namespace) -> None:
    out_dir = ensure_output_dir(Path(args.output_dir))
    pair_data = build_pair_data(args.left, args.right, args.start_date, args.end_date)
    coint_result = engle_granger_gate(
        pair_data.prices[args.left], pair_data.prices[args.right], pvalue_threshold=args.adf_pvalue_threshold
    )
    save_cointegration_summary(coint_result, out_dir / "cointegration_summary.csv")

    plot_prices(pair_data.prices, args.left, args.right, out_dir / "prices.png")
    plot_spread_and_zscore(
        pair_data.prices, args.left, args.right, coint_result.hedge_ratio, args.lookback, out_dir / "spread_zscore.png"
    )

    if not coint_result.is_cointegrated:
        pd.DataFrame(
            [{"status": "skipped", "reason": "cointegration_gate_failed", "coint_pvalue": coint_result.pvalue}]
        ).to_csv(out_dir / "run_status.csv", index=False)
        print("Cointegration gate failed. Backtest skipped.")
        return

    result = run_backtest(
        prices=pair_data.prices,
        left_symbol=args.left,
        right_symbol=args.right,
        hedge_ratio=coint_result.hedge_ratio,
        lookback=args.lookback,
        entry_z=args.entry_z,
        exit_z=args.exit_z,
        stop_z=args.stop_z,
        initial_cash=args.initial_cash,
        commission_bps=args.commission_bps,
        slippage_bps=args.slippage_bps,
    )
    save_backtest_summary(
        result,
        metadata={
            "lookback": args.lookback,
            "entry_z": args.entry_z,
            "exit_z": args.exit_z,
            "stop_z": args.stop_z,
            "hedge_ratio": coint_result.hedge_ratio,
        },
        path=out_dir / "backtest_summary.csv",
    )
    print("Single backtest completed. See outputs directory.")


def run_sweep(args: argparse.Namespace) -> None:
    out_dir = ensure_output_dir(Path(args.output_dir))
    pair_data = build_pair_data(args.left, args.right, args.start_date, args.end_date)
    coint_result = engle_granger_gate(
        pair_data.prices[args.left], pair_data.prices[args.right], pvalue_threshold=args.adf_pvalue_threshold
    )
    save_cointegration_summary(coint_result, out_dir / "cointegration_summary.csv")
    if not coint_result.is_cointegrated:
        pd.DataFrame(
            [{"status": "skipped", "reason": "cointegration_gate_failed", "coint_pvalue": coint_result.pvalue}]
        ).to_csv(out_dir / "sweep_status.csv", index=False)
        print("Cointegration gate failed. Sweep skipped.")
        return

    lookbacks = parse_int_list(args.sweep_lookbacks)
    entries = parse_float_list(args.sweep_entry_z)
    exits = parse_float_list(args.sweep_exit_z)
    stops = parse_float_list(args.sweep_stop_z)

    rows = []
    for lookback in lookbacks:
        for entry in entries:
            for exit_z in exits:
                for stop_z in stops:
                    if exit_z >= entry:
                        continue
                    result = run_backtest(
                        prices=pair_data.prices,
                        left_symbol=args.left,
                        right_symbol=args.right,
                        hedge_ratio=coint_result.hedge_ratio,
                        lookback=lookback,
                        entry_z=entry,
                        exit_z=exit_z,
                        stop_z=stop_z,
                        initial_cash=args.initial_cash,
                        commission_bps=args.commission_bps,
                        slippage_bps=args.slippage_bps,
                    )
                    rows.append(
                        {
                            "lookback": lookback,
                            "entry_z": entry,
                            "exit_z": exit_z,
                            "stop_z": stop_z,
                            "final_value": result.final_value,
                            "returns_pct": result.returns_pct,
                            "sharpe": result.sharpe,
                            "max_drawdown_pct": result.max_drawdown_pct,
                            "trades": result.trades,
                        }
                    )
    sweep = pd.DataFrame(rows).sort_values(["sharpe", "returns_pct"], ascending=False)
    sweep.to_csv(out_dir / "parameter_sweep.csv", index=False)
    print("Parameter sweep completed. See outputs/parameter_sweep.csv")


def main() -> None:
    args = parse_args()
    config = BacktestConfig(
        start_date=args.start_date,
        end_date=args.end_date,
        lookback=args.lookback,
        entry_z=args.entry_z,
        exit_z=args.exit_z,
        stop_z=args.stop_z,
        adf_pvalue_threshold=args.adf_pvalue_threshold,
        commission_bps=args.commission_bps,
        slippage_bps=args.slippage_bps,
        initial_cash=args.initial_cash,
        output_dir=Path(args.output_dir),
    )
    if args.run_sweep:
        run_sweep(args)
    else:
        run_single(config, args)


if __name__ == "__main__":
    main()

