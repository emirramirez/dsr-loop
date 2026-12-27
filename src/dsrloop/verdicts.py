import numpy as np
from .stats import dsr, skew_kurt, sharpe
from .search import SearchLog
from .signals import build_signals, strategy_returns

def standard_dsr(log: SearchLog, returns: np.ndarray, n_signals: int) -> float:
    """Standard DSR using measured trial variance."""
    best_idx = int(np.argmax(log.sharpes))
    best_w = log.weights[best_idx]
    signals = build_signals(returns, n_signals)
    r_test = returns[-signals.shape[1]:]
    rets = strategy_returns(signals, r_test, best_w)

    sr = sharpe(rets)
    sk, ku = skew_kurt(rets)
    var_trials = np.var(log.sharpes, ddof=1)
    n = len(log.sharpes)
    T = len(rets)

    return dsr(sr, n, var_trials, T, sk, ku)

def noise_dsr(log: SearchLog, returns: np.ndarray, n_signals: int, noise_var: float) -> float:
    """DSR using pure-noise variance instead of measured variance."""
    best_idx = int(np.argmax(log.sharpes))
    best_w = log.weights[best_idx]
    signals = build_signals(returns, n_signals)
    r_test = returns[-signals.shape[1]:]
    rets = strategy_returns(signals, r_test, best_w)

    sr = sharpe(rets)
    sk, ku = skew_kurt(rets)
    n = len(log.sharpes)
    T = len(rets)

    return dsr(sr, n, noise_var, T, sk, ku)
