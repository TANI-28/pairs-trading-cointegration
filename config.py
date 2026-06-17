from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BacktestConfig:
    start_date: str = "2018-01-01"
    end_date: str = "2025-01-01"
    lookback: int = 60
    entry_z: float = 2.0
    exit_z: float = 0.5
    stop_z: float = 3.5
    adf_pvalue_threshold: float = 0.05
    commission_bps: float = 5.0
    slippage_bps: float = 5.0
    initial_cash: float = 1_000_000.0
    output_dir: Path = Path("outputs")

