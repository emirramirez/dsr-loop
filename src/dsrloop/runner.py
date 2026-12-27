import itertools
import os
from multiprocessing import get_context
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import binomtest
from .market import planted_edge, pure_noise, signal_edge
from .search import independent_search, loop_search
from .verdicts import standard_dsr, noise_dsr

RESULTS = Path("results/raw")
RESULTS.mkdir(parents=True, exist_ok=True)
SUMMARY = Path("results/summary")
SUMMARY.mkdir(parents=True, exist_ok=True)

THRESHOLD = 0.95
VERDICTS = ["ind_std", "ind_noise", "loop_std", "loop_noise"]
WORKERS = min(8, os.cpu_count() or 1)

def estimate_noise_var(n_signals: int, n_est: int = 30) -> float:
    vars_ = []
    for i in range(n_est):
        r = pure_noise(10_000 + i)
        log = independent_search(r, n_signals, n_trials=50, rep=10_000 + i)
        vars_.append(np.var(log.sharpes, ddof=1))
    return float(np.mean(vars_))

def run_cell(rep: int, n_signals: int, n_trials: int, step: float, noise_var: float,
             planted_sharpe: float = 0.0, edge: str = "drift") -> dict:
    if not planted_sharpe:
        r = pure_noise(rep)
    elif edge == "signal":
        r = signal_edge(planted_sharpe, n_signals, rep)
    else:
        r = planted_edge(planted_sharpe, rep)
    log_ind = independent_search(r, n_signals, n_trials, rep)
    log_loop = loop_search(r, n_signals, n_trials, step, rep)

    return {
        "rep": rep,
        "n_signals": n_signals,
        "n_trials": n_trials,
        "step": step,
        "ind_std": standard_dsr(log_ind, r, n_signals),
        "ind_noise": noise_dsr(log_ind, r, n_signals, noise_var),
        "loop_std": standard_dsr(log_loop, r, n_signals),
        "loop_noise": noise_dsr(log_loop, r, n_signals, noise_var),
        "ind_best": max(log_ind.sharpes),
        "loop_best": max(log_loop.sharpes),
    }

def null_cell(args: tuple) -> dict:
    return run_cell(*args)

def false_pass_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Fraction of reps with DSR > THRESHOLD per cell and verdict, with 95% Wilson intervals."""
    rows = []
    for (n_sig, n_tr, step), cell in df.groupby(["n_signals", "n_trials", "step"]):
        for verdict in VERDICTS:
            passes = int((cell[verdict] > THRESHOLD).sum())
            ci = binomtest(passes, len(cell)).proportion_ci(0.95, method="wilson")
            rows.append({
                "n_signals": n_sig,
                "n_trials": n_tr,
                "step": step,
                "verdict": verdict,
                "reps": len(cell),
                "passes": passes,
                "false_pass_rate": passes / len(cell),
                "ci_low": ci.low,
                "ci_high": ci.high,
                "mean_dsr": cell[verdict].mean(),
            })
    return pd.DataFrame(rows)

def main():
    signals = [4, 12, 40]
    trials = [100, 500]
    steps = [0.1, 0.3, 1.0]
    reps = 1000

    rows = []
    with get_context("spawn").Pool(WORKERS) as pool:
        print("Estimating noise var...", flush=True)
        noise_var = dict(zip(signals, pool.map(estimate_noise_var, signals, chunksize=1)))
        tasks = [(rep, n_sig, n_tr, step, noise_var[n_sig])
                 for n_sig, rep, n_tr, step in itertools.product(signals, range(reps), trials, steps)]
        for row in pool.imap(null_cell, tasks, chunksize=6):
            rows.append(row)
            if len(rows) % 1000 == 0:
                print(f"  {len(rows)}/{len(tasks)}", flush=True)

    df = pd.DataFrame(rows).sort_values(["n_signals", "n_trials", "step", "rep"], ignore_index=True)
    out = RESULTS / "grid.csv"
    df.to_csv(out, index=False)
    print(f"Saved {out}")

    summary = false_pass_rates(df)
    out = SUMMARY / "false_pass_rates.csv"
    summary.to_csv(out, index=False)
    print(f"Saved {out}")
    print(summary.round(4).to_string(index=False))

if __name__ == "__main__":
    main()
