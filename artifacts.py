from __future__ import annotations

from pathlib import Path
from typing import Dict

import pandas as pd

from .backtest_runner import BacktestResult
from .cointegration import CointegrationResult


def ensure_output_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_cointegration_summary(result: CointegrationResult, path: Path) -> None:
    summary = pd.DataFrame(
        [
            {"metric": "is_cointegrated", "value": int(result.is_cointegrated)},
            {"metric": "coint_pvalue", "value": result.pvalue},
            {"metric": "adf_pvalue", "value": result.adf_pvalue},
            {"metric": "hedge_ratio", "value": result.hedge_ratio},
            {"metric": "spread_mean", "value": result.spread_mean},
            {"metric": "spread_std", "value": result.spread_std},
        ]
    )
    summary.to_csv(path, index=False)


def save_backtest_summary(result: BacktestResult, metadata: Dict[str, float], path: Path) -> None:
    rows = [
        {"metric": "final_value", "value": result.final_value},
        {"metric": "pnl", "value": result.pnl},
        {"metric": "returns_pct", "value": result.returns_pct},
        {"metric": "sharpe", "value": result.sharpe},
        {"metric": "max_drawdown_pct", "value": result.max_drawdown_pct},
        {"metric": "trades", "value": result.trades},
    ]
    for key, value in metadata.items():
        rows.append({"metric": key, "value": value})
    pd.DataFrame(rows).to_csv(path, index=False)

