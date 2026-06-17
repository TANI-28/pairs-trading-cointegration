from __future__ import annotations

import backtrader as bt


class PairMeanReversionStrategy(bt.Strategy):
    params = dict(
        hedge_ratio=1.0,
        lookback=60,
        entry_z=2.0,
        exit_z=0.5,
        stop_z=3.5,
        printlog=False,
    )

    def __init__(self) -> None:
        self.left = self.datas[0].close
        self.right = self.datas[1].close
        self.spread = self.left - self.p.hedge_ratio * self.right
        self.spread_ma = bt.ind.SMA(self.spread, period=self.p.lookback)
        self.spread_std = bt.ind.StdDev(self.spread, period=self.p.lookback)
        self.zscore = (self.spread - self.spread_ma) / self.spread_std

    def next(self) -> None:
        if len(self) < self.p.lookback:
            return

        z = self.zscore[0]
        if self.position:
            if abs(z) <= self.p.exit_z or abs(z) >= self.p.stop_z:
                self.close(self.datas[0])
                self.close(self.datas[1])
            return

        if z > self.p.entry_z:
            self.sell(self.datas[0], size=1)
            self.buy(self.datas[1], size=max(self.p.hedge_ratio, 1.0))
        elif z < -self.p.entry_z:
            self.buy(self.datas[0], size=1)
            self.sell(self.datas[1], size=max(self.p.hedge_ratio, 1.0))

