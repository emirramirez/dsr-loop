import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

def main():
    df = pd.read_csv("results/raw/grid.csv")
    Path("results/figures").mkdir(parents=True, exist_ok=True)

    summary = df.groupby(["n_signals", "n_trials"])[["ind_std", "loop_std", "loop_noise"]].mean().reset_index()

    fig, ax = plt.subplots(figsize=(8, 5))
    for n_sig, label in [(4, "4 signals"), (12, "12 signals")]:
        sub = summary[summary["n_signals"] == n_sig]
        ax.plot(sub["n_trials"], sub["loop_std"], marker="o", label=f"Loop std DSR ({label})")
        ax.plot(sub["n_trials"], sub["ind_std"], marker="s", linestyle="--", label=f"Indep std DSR ({label})")
        ax.plot(sub["n_trials"], sub["loop_noise"], marker="^", linestyle=":", label=f"Loop noise DSR ({label})")

    ax.axhline(0.95, color="red", linestyle="--", alpha=0.5, label="0.95 threshold")
    ax.set_xlabel("Number of trials")
    ax.set_ylabel("Mean DSR")
    ax.set_title("False-pass rate proxy: mean DSR on pure noise")
    ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left")
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig("results/figures/dsr_by_trials.png", dpi=150)
    print("Saved results/figures/dsr_by_trials.png")

if __name__ == "__main__":
    main()
