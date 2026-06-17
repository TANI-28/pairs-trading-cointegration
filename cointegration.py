from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller, coint


@dataclass
class CointegrationResult:
    is_cointegrated: bool
    pvalue: float
    hedge_ratio: float
    adf_pvalue: float
    spread_mean: float
    spread_std: float


def estimate_hedge_ratio(y: pd.Series, x: pd.Series) -> float:
    model = sm.OLS(y, sm.add_constant(x)).fit()
    return float(model.params.iloc[1])


def spread_series(y: pd.Series, x: pd.Series, hedge_ratio: float) -> pd.Series:
    return y - hedge_ratio * x


def engle_granger_gate(y: pd.Series, x: pd.Series, pvalue_threshold: float = 0.05) -> CointegrationResult:
    coint_t, coint_pvalue, _ = coint(y, x)
    hedge_ratio = estimate_hedge_ratio(y, x)
    spread = spread_series(y, x, hedge_ratio).dropna()
    adf_pvalue = float(adfuller(spread, maxlag=1, regression="c", autolag=None)[1])
    spread_std = float(np.std(spread, ddof=1))
    spread_mean = float(np.mean(spread))
    is_cointegrated = bool(coint_pvalue < pvalue_threshold and adf_pvalue < pvalue_threshold and spread_std > 0)
    return CointegrationResult(
        is_cointegrated=is_cointegrated,
        pvalue=float(coint_pvalue),
        hedge_ratio=hedge_ratio,
        adf_pvalue=adf_pvalue,
        spread_mean=spread_mean,
        spread_std=spread_std,
    )


def rolling_zscore(spread: pd.Series, lookback: int) -> pd.Series:
    mean = spread.rolling(window=lookback).mean()
    std = spread.rolling(window=lookback).std(ddof=1)
    z = (spread - mean) / std
    return z.replace([np.inf, -np.inf], np.nan)

