from __future__ import annotations

from dataclasses import dataclass

import backtrader as bt
import pandas as pd

from .backtrader_strategy import PairMeanReversionStrategy


@dataclass
class BacktestResult:
    final_value: float
    pnl: float
    returns_pct: float
    sharpe: float
    max_drawdown_pct: float
    trades: int


def _to_bt_feed(series: pd.Series) -> bt.feeds.PandasData:
    frame = pd.DataFrame(
        {
            "open": series.values,
            "high": series.values,
            "low": series.values,
            "close": series.values,
            "volume": 0.0,
            "openinterest": 0.0,
        },
        index=series.index,
    )
    return bt.feeds.PandasData(dataname=frame)


def run_backtest(
    prices: pd.DataFrame,
    left_symbol: str,
    right_symbol: str,
    hedge_ratio: float,
    lookback: int,
    entry_z: float,
    exit_z: float,
    stop_z: float,
    initial_cash: float,
    commission_bps: float,
    slippage_bps: float,
) -> BacktestResult:
    cerebro = bt.Cerebro(stdstats=False)
    cerebro.broker.setcash(initial_cash)
    cerebro.broker.setcommission(commission=commission_bps / 10_000.0)
    cerebro.broker.set_slippage_perc(slippage_bps / 10_000.0, slip_open=True, slip_limit=True, slip_match=True)

    left_data = _to_bt_feed(prices[left_symbol])
    right_data = _to_bt_feed(prices[right_symbol])
    cerebro.adddata(left_data, name=left_symbol)
    cerebro.adddata(right_data, name=right_symbol)

    cerebro.addstrategy(
        PairMeanReversionStrategy,
        hedge_ratio=hedge_ratio,
        lookback=lookback,
        entry_z=entry_z,
        exit_z=exit_z,
        stop_z=stop_z,
    )
    cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name="sharpe", timeframe=bt.TimeFrame.Days, annualize=True)
    cerebro.addanalyzer(bt.analyzers.DrawDown, _name="drawdown")
    cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name="trades")

    start_value = cerebro.broker.getvalue()
    results = cerebro.run()
    strat = results[0]
    final_value = float(cerebro.broker.getvalue())
    pnl = final_value - start_value
    returns_pct = (pnl / start_value) * 100.0

    sharpe_analysis = strat.analyzers.sharpe.get_analysis()
    sharpe = float(sharpe_analysis.get("sharperatio", 0.0) or 0.0)

    dd_analysis = strat.analyzers.drawdown.get_analysis()
    max_drawdown_pct = float(dd_analysis.max.drawdown if "max" in dd_analysis else 0.0)

    trade_analysis = strat.analyzers.trades.get_analysis()
    total_trades = int((trade_analysis.total.closed if "total" in trade_analysis and "closed" in trade_analysis.total else 0) or 0)

    return BacktestResult(
        final_value=final_value,
        pnl=pnl,
        returns_pct=returns_pct,
        sharpe=sharpe,
        max_drawdown_pct=max_drawdown_pct,
        trades=total_trades,
    )

