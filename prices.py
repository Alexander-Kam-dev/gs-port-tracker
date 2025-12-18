from typing import Iterable, Dict

import yfinance as yf


def get_current_prices(tickers: Iterable[str]) -> Dict[str, float]:
    prices: Dict[str, float] = {}
    for t in tickers:
        t = t.strip().upper()
        if not t:
            continue
        try:
            hist = yf.Ticker(t).history(period="1d", interval="1d")
            if not hist.empty:
                prices[t] = float(hist["Close"].iloc[-1])
        except Exception:
            # Skip problematic ticker; leave it out
            continue
    return prices
