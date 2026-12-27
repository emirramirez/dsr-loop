import numpy as np
from .config import T, BURN

def signal_spec(n_signals: int) -> tuple[list[int], list[int]]:
    """Lags and momentum lookbacks that make up each signal set."""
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
    return lags, moms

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

    lags, moms = signal_spec(n_signals)

    days = np.arange(BURN, BURN + T)
    # Previous 120-day volatility, the same for every signal on a given day
    vol = np.array([r[idx - 120:idx].std() for idx in days])

    # Daily lags (scaled by recent vol)
    for i, lag in enumerate(lags):
        # Use return from lag days ago
        signals[i] = np.divide(r[days - lag], vol, out=np.zeros(T), where=vol > 0)

    # Momentum signals
    for j, L in enumerate(moms):
        # Cumulative return over last L days, scaled by sqrt(L) * vol
        cum = np.array([r[idx - L:idx].sum() for idx in days])
        signals[len(lags) + j] = np.divide(cum, vol * np.sqrt(L), out=np.zeros(T), where=vol > 0)

    return signals


def signals_on_day(r: np.ndarray, idx: int, lags: np.ndarray, moms: list[int]) -> np.ndarray:
    """The column of build_signals for day idx of the full series, using only returns before idx."""
    vol = r[idx - 120:idx].std()
    if not vol > 0:
        return np.zeros(len(lags) + len(moms))
    return np.concatenate([r[idx - lags] / vol, [r[idx - L:idx].sum() / (vol * np.sqrt(L)) for L in moms]])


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
