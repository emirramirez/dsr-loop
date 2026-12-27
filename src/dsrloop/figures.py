import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pathlib import Path

NOMINAL = 0.05
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
# verdict column -> (label, color, marker, horizontal offset so the CI bars don't overlap)
SERIES = {
    "ind_std": ("Independent, standard DSR", "#257de0", "s", -0.08),
    "loop_std": ("Loop, standard DSR", "#f47230", "o", 0.0),
    "loop_noise": ("Loop, noise-variance DSR", "#00b894", "^", 0.08),
}

def main():
    df = pd.read_csv("results/summary/false_pass_rates.csv")
    out = Path("results/figures/false_pass_rates.png")
    out.parent.mkdir(parents=True, exist_ok=True)

    signals = sorted(df["n_signals"].unique())
    trials = sorted(df["n_trials"].unique())
    reps = int(df["reps"].iloc[0])

    fig, axes = plt.subplots(1, len(signals), figsize=(3.4 * len(signals), 4.6),
                             sharey=True, squeeze=False)
    for ax, n_sig in zip(axes[0], signals):
        for verdict, (label, color, marker, dx) in SERIES.items():
            sub = df[(df["n_signals"] == n_sig) & (df["verdict"] == verdict)].sort_values("n_trials")
            x = [trials.index(n) + dx for n in sub["n_trials"]]
            rate = sub["false_pass_rate"]
            # clip: at 0 or 1 the Wilson bound can miss the rate by float rounding
            yerr = [(rate - sub["ci_low"]).clip(lower=0), (sub["ci_high"] - rate).clip(lower=0)]
            ax.errorbar(x, rate, yerr=yerr, color=color, marker=marker, markersize=7,
                        linewidth=2, elinewidth=1.5, capsize=3, label=label)

        ax.axhline(NOMINAL, color=MUTED, linestyle=(0, (6, 4)), linewidth=1.5, zorder=1,
                   label=f"Nominal {NOMINAL:.0%}")
        ax.set_title(f"{n_sig} signals", fontsize=11, color=INK)
        ax.set_xticks(range(len(trials)), [str(n) for n in trials])
        ax.set_xlim(-0.4, len(trials) - 0.6)
        ax.set_xlabel("Number of trials", color=MUTED)
        ax.tick_params(colors=MUTED, length=0)
        ax.grid(axis="y", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right", "left"):
            ax.spines[side].set_visible(False)
        ax.spines["bottom"].set_color(GRID)

    # Leave a little room below zero so markers at a 0% rate aren't cut off
    top = axes[0, 0].get_ylim()[1]
    axes[0, 0].set_ylim(-0.03 * top, top)
    axes[0, 0].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[0, 0].set_ylabel("False-pass rate (DSR > 0.95)", color=MUTED)
    fig.suptitle(f"False-pass rate on pure noise ({reps:,} reps, 95% Wilson intervals)",
                 fontsize=12, color=INK)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=2, frameon=False, labelcolor=INK)
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(out, dpi=150)
    print(f"Saved {out}")

if __name__ == "__main__":
    main()
