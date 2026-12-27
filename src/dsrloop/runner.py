import numpy as np
import pandas as pd
from .market import pure_noise
from .search import independent_search, loop_search
from .verdicts import standard_dsr, noise_dsr

def run_one(rep: int, n_signals: int = 4, n_trials: int = 100, step: float = 0.3) -> dict:
    r = pure_noise(rep)

    log_ind = independent_search(r, n_signals, n_trials, rep)
    log_loop = loop_search(r, n_signals, n_trials, step, rep)

    # Rough pure-noise variance estimate (from a few independent trials)
    noise_vars = []
    for i in range(20):
        tmp = independent_search(pure_noise(1000 + i), n_signals, 50, 1000 + i)
        noise_vars.append(np.var(tmp.sharpes, ddof=1))
    noise_var = float(np.mean(noise_vars))

    return {
        "rep": rep,
        "ind_std_dsr": standard_dsr(log_ind, r, n_signals),
        "loop_std_dsr": standard_dsr(log_loop, r, n_signals),
        "loop_noise_dsr": noise_dsr(log_loop, r, n_signals, noise_var),
        "ind_best_sr": max(log_ind.sharpes),
        "loop_best_sr": max(log_loop.sharpes),
    }

def main():
    rows = []
    for rep in range(10):
        rows.append(run_one(rep))
        print(f"finished rep {rep}")

    df = pd.DataFrame(rows)
    print(df.mean(numeric_only=True))
    df.to_csv("results/raw/pilot.csv", index=False)

if __name__ == "__main__":
    main()
