"""Mechanism: how the DSR bar and the winner's Sharpe move as a search on pure noise runs."""
import itertools
from multiprocessing import get_context
import numpy as np
import pandas as pd
from .market import pure_noise
from .runner import SUMMARY, WORKERS, estimate_noise_var
from .search import independent_search, loop_search
from .stats import expected_max_sharpe

N_TRIALS = 500
FIRST = 10  # the variance of fewer trials is too noisy to be useful
TRIALS = np.arange(1, N_TRIALS + 1)
BAR_FACTOR = np.array([expected_max_sharpe(1.0, k) for k in TRIALS])  # the bar is this times the trials' standard deviation

def bar_path(args: tuple) -> np.ndarray:
    """Winner's Sharpe and standard DSR bar after each trial, for one search. Shape (2, trials)."""
    search, rep, n_signals, step = args
    r = pure_noise(rep)
    if search == "loop":
        log = loop_search(r, n_signals, N_TRIALS, step, rep)
    else:
        log = independent_search(r, n_signals, N_TRIALS, rep)
    sharpes = np.array(log.sharpes)
    total, squares = np.cumsum(sharpes), np.cumsum(sharpes**2)
    var = (squares - total**2 / TRIALS)[FIRST - 1:] / (TRIALS[FIRST - 1:] - 1)  # sample variance of trials so far
    return np.array([np.maximum.accumulate(sharpes)[FIRST - 1:], np.sqrt(var) * BAR_FACTOR[FIRST - 1:]])

def main():
    signals = [4, 12, 40]
    step = 0.3
    reps = 1000
    annual = np.sqrt(252)

    parts = []
    with get_context("spawn").Pool(WORKERS) as pool:
        noise_var = dict(zip(signals, pool.map(estimate_noise_var, signals, chunksize=1)))
        for search, n_sig in itertools.product(["independent", "loop"], signals):
            tasks = [(search, rep, n_sig, step) for rep in range(reps)]
            paths = np.array(pool.map(bar_path, tasks, chunksize=10)) * annual
            mean, se = paths.mean(axis=0), paths.std(axis=0, ddof=1) / np.sqrt(reps)
            parts.append(pd.DataFrame({
                "search": search, "n_signals": n_sig, "step": step if search == "loop" else np.nan,
                "reps": reps, "trial": TRIALS[FIRST - 1:],
                "winner": mean[0], "winner_se": se[0], "standard_bar": mean[1], "standard_bar_se": se[1],
                "noise_bar": np.sqrt(noise_var[n_sig]) * BAR_FACTOR[FIRST - 1:] * annual,
            }))

    out = SUMMARY / "mechanism.csv"
    pd.concat(parts).round(5).to_csv(out, index=False)
    print(f"Saved {out}")

if __name__ == "__main__":
    main()
