import numpy as np
import pandas as pd

from src.cointegration import engle_granger_gate, rolling_zscore


def test_engle_granger_detects_cointegration_for_constructed_pair():
    np.random.seed(7)
    n = 400
    x = np.cumsum(np.random.normal(0, 1, n))
    eps = np.random.normal(0, 0.5, n)
    y = 1.8 * x + eps

    xs = pd.Series(x)
    ys = pd.Series(y)
    result = engle_granger_gate(ys, xs, pvalue_threshold=0.05)
    assert result.is_cointegrated is True
    assert result.hedge_ratio > 1.0


def test_rolling_zscore_has_nans_for_warmup_window():
    spread = pd.Series(np.linspace(-1, 1, 100))
    z = rolling_zscore(spread, lookback=20)
    assert z.iloc[:19].isna().all()
    assert z.iloc[25:].notna().all()

