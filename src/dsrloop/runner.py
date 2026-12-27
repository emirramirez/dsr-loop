import itertools
import numpy as np
import pandas as pd
from pathlib import Path
from scipy.stats import binomtest
from .market import planted_edge, pure_noise
from .search import independent_search, loop_search
from .verdicts import standard_dsr, noise_dsr

RESULTS = Path("results/raw")
RESULTS.mkdir(parents=True, exist_ok=True)
SUMMARY = Path("results/summary")
SUMMARY.mkdir(parents=True, exist_ok=True)

THRESHOLD = 0.95
VERDICTS = ["ind_std", "loop_std", "loop_noise"]

def estimate_noise_var(n_signals: int, n_est: int = 30) -> float:
    vars_ = []
    for i in range(n_est):
        r = pure_noise(10_000 + i)
        log = independent_search(r, n_signals, n_trials=50, rep=10_000 + i)
        vars_.append(np.var(log.sharpes, ddof=1))
    return float(np.mean(vars_))

def run_cell(rep: int, n_signals: int, n_trials: int, step: float, noise_var: float,
             planted_sharpe: float = 0.0) -> dict:
    r = planted_edge(planted_sharpe, rep) if planted_sharpe else pure_noise(rep)
    log_ind = independent_search(r, n_signals, n_trials, rep)
    log_loop = loop_search(r, n_signals, n_trials, step, rep)

    return {
        "rep": rep,
        "n_signals": n_signals,
        "n_trials": n_trials,
        "step": step,
        "ind_std": standard_dsr(log_ind, r, n_signals),
        "loop_std": standard_dsr(log_loop, r, n_signals),
        "loop_noise": noise_dsr(log_loop, r, n_signals, noise_var),
        "ind_best": max(log_ind.sharpes),
        "loop_best": max(log_loop.sharpes),
    }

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
    steps = [0.3]
    reps = 1000

    rows = []
    for n_sig, n_tr, step in itertools.product(signals, trials, steps):
        print(f"Estimating noise var for {n_sig} signals...")
        noise_var = estimate_noise_var(n_sig)
        print(f"Running {n_sig} signals, {n_tr} trials, step={step}")
        for rep in range(reps):
            rows.append(run_cell(rep, n_sig, n_tr, step, noise_var))
            if (rep + 1) % 100 == 0:
                print(f"  rep {rep + 1}/{reps}")

    df = pd.DataFrame(rows)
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
