from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import pandas as pd
import yfinance as yf


@dataclass
class PairData:
    left: str
    right: str
    prices: pd.DataFrame
    returns: pd.DataFrame


def fetch_adjusted_close(ticker: str, start_date: str, end_date: str) -> pd.Series:
    data = yf.download(ticker, start=start_date, end=end_date, auto_adjust=True, progress=False)
    if data.empty:
        raise ValueError(f"No data returned for {ticker}")
    close = data["Close"].rename(ticker)
    close.index = pd.to_datetime(close.index).tz_localize(None)
    return close


def build_price_frame(tickers: Iterable[str], start_date: str, end_date: str) -> pd.DataFrame:
    frames = [fetch_adjusted_close(t, start_date, end_date) for t in tickers]
    prices = pd.concat(frames, axis=1).sort_index()
    prices = prices.dropna(how="all")
    prices = prices.ffill().dropna()
    return prices


def build_pair_data(left: str, right: str, start_date: str, end_date: str) -> PairData:
    prices = build_price_frame([left, right], start_date, end_date)
    returns = prices.pct_change().dropna()
    return PairData(left=left, right=right, prices=prices, returns=returns)

