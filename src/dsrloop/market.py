import numpy as np
from .config import T, BURN, rng_for
from .signals import signal_spec, signals_on_day

def pure_noise(rep: int = 0) -> np.ndarray:
    """Pure noise returns of length T + BURN."""
    rng = rng_for(0, rep)
    return rng.normal(0, 0.01, T + BURN)

def planted_edge(annual_sharpe: float, rep: int = 0) -> np.ndarray:
    """
    Returns with a known annualized Sharpe.
    Mean is set so the realized Sharpe is approximately the target.
    """
    rng = rng_for(1, rep)
    daily_vol = 0.01
    daily_mean = annual_sharpe / np.sqrt(252) * daily_vol
    return rng.normal(daily_mean, daily_vol, T + BURN)

def hidden_weights(n_signals: int, rep: int = 0) -> np.ndarray:
    """Random unit weights of the strategy that earns the edge in signal_edge."""
    w = rng_for(4, rep, n_signals).normal(size=n_signals)
    return w / np.linalg.norm(w)

def signal_edge(annual_sharpe: float, n_signals: int, rep: int = 0) -> np.ndarray:
    """
    Returns with an edge the signals can predict: return = c * position + noise.
    The position (+1 or -1) follows hidden weights on the same signals the searches use, so the
    hidden strategy has roughly the target annualized Sharpe. The burn-in is pure noise.
    """
    r = rng_for(3, rep).normal(0, 0.01, T + BURN)
    c = annual_sharpe / np.sqrt(252) * 0.01
    w = hidden_weights(n_signals, rep)
    lags, moms = signal_spec(n_signals)
    lags = np.array(lags)
    for idx in range(BURN, T + BURN):
        r[idx] += c if w @ signals_on_day(r, idx, lags, moms) > 0 else -c
    return r

def make_returns(rep: int, n_signals: int, planted_sharpe: float = 0.0, edge: str = "drift") -> np.ndarray:
    """Pure noise if planted_sharpe is 0, otherwise returns with the given kind of edge."""
    if not planted_sharpe:
        return pure_noise(rep)
    if edge == "signal":
        return signal_edge(planted_sharpe, n_signals, rep)
    return planted_edge(planted_sharpe, rep)

def sign_randomize(returns: np.ndarray, rep: int = 0) -> np.ndarray:
    """Randomly flip the sign of each return (destroys any edge)."""
    rng = rng_for(2, rep)
    signs = rng.choice([-1.0, 1.0], size=len(returns))
    return returns * signs
