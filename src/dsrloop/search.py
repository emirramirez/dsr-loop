import numpy as np
from dataclasses import dataclass
from .config import rng_for
from .signals import build_signals, strategy_returns
from .stats import sharpe

@dataclass
class SearchLog:
    weights: list[np.ndarray]
    sharpes: list[float]
    accepted: list[bool]
    parent: list[int]

def independent_search(r: np.ndarray, n_signals: int, n_trials: int, rep: int = 0) -> SearchLog:
    """Draw independent random weight vectors."""
    signals = build_signals(r, n_signals)
    return independent_trials(signals, r[-len(signals[0]):], n_trials, rep)

def independent_trials(signals: np.ndarray, r_test: np.ndarray, n_trials: int, rep: int = 0) -> SearchLog:
    """independent_search on signals that are already built, for any window of days."""
    rng = rng_for(10, rep)
    n_signals = len(signals)

    weights = []
    sharpes = []
    accepted = []
    parent = []

    for i in range(n_trials):
        w = rng.normal(size=n_signals)
        w /= np.linalg.norm(w)
        rets = strategy_returns(signals, r_test, w)
        sr = sharpe(rets)

        weights.append(w)
        sharpes.append(sr)
        accepted.append(True)
        parent.append(-1)

    return SearchLog(weights, sharpes, accepted, parent)

def loop_search(r: np.ndarray, n_signals: int, n_trials: int, step: float, rep: int = 0) -> SearchLog:
    """Refine-the-winner loop."""
    signals = build_signals(r, n_signals)
    return loop_trials(signals, r[-len(signals[0]):], n_trials, step, rep)

def loop_trials(signals: np.ndarray, r_test: np.ndarray, n_trials: int, step: float, rep: int = 0) -> SearchLog:
    """loop_search on signals that are already built, for any window of days."""
    rng = rng_for(11, rep)
    n_signals = len(signals)

    weights = []
    sharpes = []
    accepted = []
    parent = []

    # First trial is random
    w = rng.normal(size=n_signals)
    w /= np.linalg.norm(w)
    best_sr = -999.0
    best_w = w

    for i in range(n_trials):
        if i > 0:
            noise = rng.normal(size=n_signals)
            candidate = best_w + step / np.sqrt(n_signals) * noise
            candidate /= np.linalg.norm(candidate)
            w = candidate

        rets = strategy_returns(signals, r_test, w)
        sr = sharpe(rets)

        weights.append(w.copy())
        sharpes.append(sr)
        improved = bool(sr > best_sr)
        accepted.append(improved)
        parent.append(-1 if i == 0 else i - 1)

        if improved:
            best_sr = sr
            best_w = w.copy()

    return SearchLog(weights, sharpes, accepted, parent)
