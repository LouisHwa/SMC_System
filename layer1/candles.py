"""Shared candle representation."""
from dataclasses import dataclass


@dataclass
class Candle:
    i: int
    o: float
    h: float
    l: float
    c: float
    vol: float = 0.0

    @property
    def bullish(self):
        return self.c >= self.o

    @property
    def rng(self):
        return self.h - self.l


def from_dataframe(df):
    """Convert a cached MT5 dataframe into Candle objects plus a time index."""
    candles = [
        Candle(i, r.open, r.high, r.low, r.close, getattr(r, "tickvol", 0.0))
        for i, r in enumerate(df.itertuples())
    ]
    return candles, df["time"].tolist()