"""Power: how often each verdict passes when the returns have a planted edge."""
import itertools
import os
from multiprocessing import get_context
import pandas as pd
from .runner import RESULTS, SUMMARY, estimate_noise_var, false_pass_rates, run_cell

WORKERS = min(8, os.cpu_count() or 1)

def power_cell(args: tuple) -> dict:
    planted_sharpe, *cell = args
    return {"planted_sharpe": planted_sharpe, **run_cell(*cell, planted_sharpe=planted_sharpe)}

def power_rates(df: pd.DataFrame) -> pd.DataFrame:
    """Fraction of reps with DSR > THRESHOLD per planted Sharpe, cell and verdict."""
    parts = []
    for planted_sharpe, group in df.groupby("planted_sharpe"):
        rates = false_pass_rates(group).rename(columns={"false_pass_rate": "power"})
        rates.insert(0, "planted_sharpe", planted_sharpe)
        parts.append(rates)
    return pd.concat(parts, ignore_index=True)

def main():
    sharpes = [1.0, 2.0, 3.0]
    signals = [4, 12, 40]
    trials = [100, 500]
    step = 0.3
    reps = 1000

    rows = []
    with get_context("spawn").Pool(WORKERS) as pool:
        print("Estimating noise var...", flush=True)
        noise_var = dict(zip(signals, pool.map(estimate_noise_var, signals, chunksize=1)))
        tasks = [(s, rep, n_sig, n_tr, step, noise_var[n_sig])
                 for s, rep, n_sig, n_tr in itertools.product(sharpes, range(reps), signals, trials)]
        for row in pool.imap(power_cell, tasks, chunksize=6):
            rows.append(row)
            if len(rows) % 1000 == 0:
                print(f"  {len(rows)}/{len(tasks)}", flush=True)

    df = pd.DataFrame(rows)
    out = RESULTS / "power_grid.csv"
    df.to_csv(out, index=False)
    print(f"Saved {out}")

    summary = power_rates(df)
    out = SUMMARY / "power.csv"
    summary.to_csv(out, index=False)
    print(f"Saved {out}")
    print(summary.round(4).to_string(index=False))

if __name__ == "__main__":
    main()
