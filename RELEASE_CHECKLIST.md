# Release Checklist

## Functional

- [ ] Install dependencies from `requirements.txt`
- [ ] Run `pytest -q`
- [ ] Run single backtest command and confirm artifacts are created
- [ ] Run parameter sweep command and confirm `parameter_sweep.csv` is created

## Output Quality

- [ ] `cointegration_summary.csv` has valid p-values and hedge ratio
- [ ] `backtest_summary.csv` includes Sharpe, return, drawdown, trades
- [ ] `prices.png` and `spread_zscore.png` are readable
- [ ] `parameter_sweep.csv` sorted by Sharpe and returns

## Documentation

- [ ] Fill in README Results section with real metrics
- [ ] Add sample artifact screenshots to README (optional)
- [ ] Ensure resume bullet text matches implemented features exactly

## GitHub

- [ ] Commit with clear message
- [ ] Publish repository
- [ ] Tag `v1.0.0`
- [ ] Add topics: `quant`, `pairs-trading`, `cointegration`, `backtrader`, `statsmodels`

