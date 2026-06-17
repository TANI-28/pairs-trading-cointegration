# Pairs Trading Engine with Engle-Granger Cointegration

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Strategy](https://img.shields.io/badge/Strategy-Pairs%20Trading-brightgreen)
![Framework](https://img.shields.io/badge/Backtesting-Backtrader-orange)
![Stats](https://img.shields.io/badge/Statistics-Statsmodels-purple)
![Status](https://img.shields.io/badge/Status-Portfolio%20Ready-success)
![License](https://img.shields.io/badge/License-Educational-lightgrey)

An end-to-end statistical arbitrage pipeline that screens pairs for long-run equilibrium relationships, constructs a mean-reversion spread, and evaluates trading rules through Backtrader with reproducible artifacts and parameter sweeps.

This repository is designed to be:
- **Statistically defendable** (Engle-Granger cointegration, ADF checks, hedge-ratio estimation)
- **Engineering-defendable** (modular code, CLI sweeps, tests, CSV/PNG outputs)
- **Trading-defendable** (z-score entry/exit logic, costs, slippage, gate-based execution)

## Tech Stack

- Python
- pandas
- NumPy
- statsmodels
- Backtrader
- matplotlib
- yfinance
- pytest

## Key Features

- Robust data ingest for pair prices with forward-fill and alignment controls
- Engle-Granger cointegration gate (`statsmodels.tsa.stattools.coint`)
- OLS hedge-ratio estimation for spread construction
- Backtrader mean-reversion strategy on rolling spread z-score
- Parameter sweep CLI (`lookback`, `entry_z`, `exit_z`, `stop_z`)
- Automated artifacts: summaries, plots, and sweep output tables
- Cointegration gating: backtest runs only when statistical tests pass

## Architecture

```mermaid
flowchart LR
    A[CLI Parameters] --> B[data_ingest.py]
    B --> C[Aligned Price Series]
    C --> D[cointegration.py]
    D --> E[Cointegration Gate]
    E -->|pass| F[backtrader_strategy.py]
    F --> G[backtest_runner.py]
    G --> H[artifacts.py]
    C --> I[plotting.py]
    I --> H
    H --> J[CSV + PNG Outputs]
    E -->|fail| K[Skip Run + Status Artifact]
```

## Repository Structure

```text
pairs-trading-cointegration-engine/
  src/
    __init__.py
    config.py
    data_ingest.py
    cointegration.py
    backtrader_strategy.py
    backtest_runner.py
    plotting.py
    artifacts.py
    main.py
  tests/
    __init__.py
    test_cointegration.py
  outputs/                         # generated at runtime (gitignored)
  requirements.txt
  pytest.ini
  README.md
  RELEASE_CHECKLIST.md
  .gitignore
  .gitattributes
```

## Setup

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Quick Start

Single backtest:

```bash
python -m src.main \
  --left MSFT \
  --right AAPL \
  --start-date 2018-01-01 \
  --end-date 2025-01-01 \
  --lookback 60 \
  --entry-z 2.0 \
  --exit-z 0.5 \
  --stop-z 3.5 \
  --output-dir outputs
```

Parameter sweep:

```bash
python -m src.main \
  --left MSFT \
  --right AAPL \
  --run-sweep \
  --sweep-lookbacks 40,60,90 \
  --sweep-entry-z 1.5,2.0,2.5 \
  --sweep-exit-z 0.25,0.5,0.75 \
  --sweep-stop-z 3.0,3.5,4.0 \
  --output-dir outputs
```

Run unit tests:

```bash
pytest -q
```

## Outputs

Single run:

- `outputs/cointegration_summary.csv`
- `outputs/backtest_summary.csv` (if gate passes)
- `outputs/prices.png`
- `outputs/spread_zscore.png`
- `outputs/run_status.csv` (if gate fails)

Sweep run:

- `outputs/cointegration_summary.csv`
- `outputs/parameter_sweep.csv` (if gate passes)
- `outputs/sweep_status.csv` (if gate fails)

`backtest_summary.csv` includes:

- Final portfolio value and PnL
- Return (%), Sharpe ratio, max drawdown
- Number of closed trades
- Strategy parameters and hedge ratio

## Results

Use this section to report your latest run in a recruiter-friendly way.

### Latest Experiment Snapshot

- **Run date:** `YYYY-MM-DD`
- **Pair:** `MSFT / AAPL` (example)
- **Sample period:** `2018-01-01` to `2025-01-01`
- **Cointegration gate:** `Pass / Fail`

### Statistical Screening

- **Engle-Granger p-value:** `...`
- **ADF p-value on spread:** `...`
- **Estimated hedge ratio (OLS):** `...`
- **Spread mean / std:** `... / ...`

### Backtest Performance

- **Best sweep config:** `lookback=..., entry_z=..., exit_z=..., stop_z=...`
- **Return (%):** `...`
- **Sharpe ratio:** `...`
- **Max drawdown (%):** `...`
- **Closed trades:** `...`

### Interpretation

- The cointegration gate filters out pairs without a stable long-run equilibrium relationship.
- Mean-reversion signals are generated from rolling z-scores of the OLS spread.
- Parameter sweeps help compare sensitivity to lookback and threshold choices under transaction costs.

### Suggested Evidence to Add

- Include `prices.png` and `spread_zscore.png` screenshots in the repository.
- Add top rows from `parameter_sweep.csv` to show robustness across parameter grids.
- Run 2-3 different pairs to demonstrate the gate behavior (pass vs fail cases).

## Reproducibility

- CLI arguments fully control pair, date range, and strategy parameters
- Cointegration and backtest summaries are written to versionable CSV artifacts
- Sweep mode exports a ranked parameter grid for post-run analysis
- Unit tests validate cointegration detection on synthetic data

## Mathematical Core

**Step 1 — Hedge ratio (OLS):**

\[
y_t = \alpha + \beta x_t + \epsilon_t
\]

Spread: \( s_t = y_t - \beta x_t \)

**Step 2 — Engle-Granger cointegration test:**

- Run `coint(y, x)` from statsmodels
- Confirm spread stationarity with ADF on residuals

**Step 3 — Trading signal:**

\[
z_t = \frac{s_t - \mu_{t,L}}{\sigma_{t,L}}
\]

where \(\mu_{t,L}\) and \(\sigma_{t,L}\) are rolling mean and std over lookback \(L\).

**Entry / exit rules:**

- Enter when \(|z_t| > entry\_z\)
- Exit when \(|z_t| \leq exit\_z\) or stop at \(|z_t| \geq stop\_z\)

## Validation

Run tests:

```bash
pytest -q
```

Tests include:

- Engle-Granger detection on a synthetically cointegrated pair
- Rolling z-score warmup behavior (NaN handling for initial window)

## What Interviewers Usually Ask

- Why Engle-Granger instead of Johansen?
- How do you prevent look-ahead bias in hedge-ratio estimation?
- What happens when cointegration breaks in live trading?
- Why gate on both cointegration p-value and ADF?
- How are transaction costs and slippage modeled?

## Design Notes

- Cointegration gate prevents trading pairs that do not show stable long-run relation.
- Spread is constructed via OLS hedge ratio.
- Entry/exit/stop z-score thresholds are explicitly sweepable from CLI.
- Commission and slippage are integrated into backtest execution.

## Limitations

- Uses close-to-close bars; no microstructure modeling.
- Static full-sample hedge ratio (no rolling Kalman update).
- No portfolio-level exposure controls across multiple pairs.
- Yahoo Finance data is suitable for prototyping, not production execution.

## Production Extensions

- Rolling or Kalman-filter hedge ratio updates
- Walk-forward retraining and out-of-sample validation
- Multi-pair capital allocation with risk budgeting
- Borrow/short constraints and corporate action handling
- Execution-aware slippage and market-impact models

## Release Checklist

Before publishing:

- [ ] Run `pytest -q`
- [ ] Run single backtest and confirm artifacts
- [ ] Run parameter sweep and confirm `parameter_sweep.csv`
- [ ] Fill Results section with real metrics
- [ ] Add sample plot screenshots to repository
- [ ] Tag a release (`v1.0.0`) with short release notes

## License

Educational use for portfolio and interview preparation.
