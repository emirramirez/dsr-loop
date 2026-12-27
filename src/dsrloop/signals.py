import numpy as np
from .config import T, BURN

def build_signals(r: np.ndarray, n_signals: int) -> np.ndarray:
    """
    Build signals from returns.
    r: full return series of length T + BURN
    Returns signals of shape (n_signals, T)
    signals[:, t] uses only returns through day t-1 (relative to the test window).
    """
    r = np.asarray(r, dtype=float)
    assert len(r) >= T + BURN

    # Work on the full series, then slice to the test window
    signals = np.zeros((n_signals, T))

    if n_signals == 4:
        lags = [1, 2]
        moms = [5, 10]
    elif n_signals == 12:
        lags = [1, 2, 3, 4, 5]
        moms = [5, 10, 20, 40, 60, 90, 120]
    elif n_signals == 40:
        lags = list(range(1, 34))
        moms = [5, 10, 20, 40, 60, 90, 120]
    else:
        raise ValueError(f"Unsupported n_signals: {n_signals}")

    # Daily lags (scaled by recent vol)
    for i, lag in enumerate(lags):
        for t in range(T):
            idx = t + BURN
            # Use return from lag days ago
            raw = r[idx - lag]
            # Scale by previous 120-day volatility
            vol = r[idx - 120:idx].std()
            signals[i, t] = raw / vol if vol > 0 else 0.0

    # Momentum signals
    offset = len(lags)
    for j, L in enumerate(moms):
        for t in range(T):
            idx = t + BURN
            # Cumulative return over last L days, scaled by sqrt(L) * vol
            cum = r[idx - L:idx].sum()
            vol = r[idx - 120:idx].std()
            signals[offset + j, t] = cum / (vol * np.sqrt(L)) if vol > 0 else 0.0

    return signals


def strategy_returns(signals: np.ndarray, r_test: np.ndarray, w: np.ndarray) -> np.ndarray:
    """
    signals: (D, T)
    r_test: (T,)
    w: (D,)
    Returns strategy returns of shape (T,)
    Position = +1 if weighted signal > 0 else -1
    """
    weighted = w @ signals          # (T,)
    position = np.where(weighted > 0, 1.0, -1.0)
    return position * r_test
