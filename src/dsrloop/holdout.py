"""One-look holdout: search on the first days, then test the winner once on the rest."""
import itertools
from multiprocessing import get_context
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from .config import T
from .market import make_returns
from .runner import RESULTS, SUMMARY, THRESHOLD, WORKERS
from .search import SearchLog, independent_trials, loop_trials
from .signals import build_signals, strategy_returns
from .stats import psr, sharpe, skew_kurt

SEARCH_DAYS = 750  # the remaining 500 days are the holdout
TRIALS = [100, 500]
STEPS = [0.1, 0.3, 1.0]
CELL = ["edge", "planted_sharpe", "n_signals", "n_trials", "search", "step"]

def run_searches(signals: np.ndarray, r_test: np.ndarray, rep: int) -> dict[tuple, SearchLog]:
    """Both searches on the search days only. Shorter searches are the first trials of these."""
    signals, r_test = signals[:, :SEARCH_DAYS], r_test[:SEARCH_DAYS]
    logs = {("independent", 0.0): independent_trials(signals, r_test, max(TRIALS), rep)}
    for step in STEPS:
        logs["loop", step] = loop_trials(signals, r_test, max(TRIALS), step, rep)
    return logs

def holdout_psr(signals: np.ndarray, r_test: np.ndarray, w: np.ndarray) -> float:
    """Probability that the true Sharpe is above zero, from the holdout days. No correction for trials."""
    rets = strategy_returns(signals[:, SEARCH_DAYS:], r_test[SEARCH_DAYS:], w)
    return psr(sharpe(rets), 0.0, len(rets), *skew_kurt(rets))

def holdout_cell(args: tuple) -> list[dict]:
    edge, planted_sharpe, rep, n_signals = args
    r = make_returns(rep, n_signals, planted_sharpe, edge)
    signals, r_test = build_signals(r, n_signals), r[-T:]
    rows = []
    for ((search, step), log), n_trials in itertools.product(run_searches(signals, r_test, rep).items(), TRIALS):
        w = log.weights[int(np.argmax(log.sharpes[:n_trials]))]
        rows.append({"edge": edge, "planted_sharpe": planted_sharpe, "rep": rep, "n_signals": n_signals,
                     "n_trials": n_trials, "search": search, "step": step, "psr": holdout_psr(signals, r_test, w)})
    return rows

def pass_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Share of reps whose holdout test passes, with 95% Wilson intervals."""
    rows = []
    for key, cell in df.groupby(CELL):
        passes = int((cell["psr"] > THRESHOLD).sum())
        ci = binomtest(passes, len(cell)).proportion_ci(0.95, method="wilson")
        rows.append({**dict(zip(CELL, key)), "reps": len(cell), "passes": passes,
                     "pass_rate": passes / len(cell), "ci_low": ci.low, "ci_high": ci.high})
    return pd.DataFrame(rows)

def main():
    markets = [("noise", 0.0), *itertools.product(["drift", "signal"], [1.0, 2.0, 3.0])]
    tasks = [(edge, s, rep, n_sig) for (edge, s), rep, n_sig in itertools.product(markets, range(1000), [4, 12, 40])]
    rows = []
    with get_context("spawn").Pool(WORKERS) as pool:
        for i, cell in enumerate(pool.imap(holdout_cell, tasks, chunksize=6), 1):
            rows.extend(cell)
            if i % 3000 == 0:
                print(f"  {i}/{len(tasks)}", flush=True)

    df = pd.DataFrame(rows)
    df.to_csv(RESULTS / "holdout.csv", index=False)
    out = SUMMARY / "holdout.csv"
    pass_rates(df).to_csv(out, index=False)
    print(f"Saved {out}")

if __name__ == "__main__":
    main()
