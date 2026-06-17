from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from .cointegration import rolling_zscore


def plot_prices(prices: pd.DataFrame, left: str, right: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(11, 6))
    prices[left].plot(ax=ax, label=left)
    prices[right].plot(ax=ax, label=right)
    ax.set_title("Pair Price Series")
    ax.legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=180)
    plt.close(fig)


def plot_spread_and_zscore(
    prices: pd.DataFrame, left: str, right: str, hedge_ratio: float, lookback: int, output_path: Path
) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    spread = prices[left] - hedge_ratio * prices[right]
    zscore = rolling_zscore(spread, lookback=lookback)

    fig, axes = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
    spread.plot(ax=axes[0], color="tab:blue")
    axes[0].set_title("Spread Series")
    axes[0].axhline(spread.mean(), color="black", linestyle="--", linewidth=1)

    zscore.plot(ax=axes[1], color="tab:orange")
    axes[1].axhline(2.0, color="red", linestyle="--", linewidth=1)
    axes[1].axhline(-2.0, color="red", linestyle="--", linewidth=1)
    axes[1].axhline(0.0, color="black", linestyle="-", linewidth=1)
    axes[1].set_title("Rolling Z-Score")
    fig.tight_layout()
    fig.savefig(output_path, dpi=180)
    plt.close(fig)

