import itertools
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from pathlib import Path

NOMINAL = 0.05
STEP = 0.3  # loop step shown in the false-pass and power figures
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
# verdict column -> (label, horizontal offset so the CI bars don't overlap, line and marker style).
# Color shows the search; solid lines and filled markers are the standard DSR, dashed and open the noise DSR.
IND = {"color": "#257de0", "marker": "s"}
LOOP = {"color": "#f47230", "marker": "o"}
STANDARD = {"linestyle": "-"}
NOISE = {"linestyle": (0, (2, 1.2)), "markerfacecolor": "white", "markeredgewidth": 1.5}
SERIES = {
    "ind_std": ("Independent, standard DSR", -0.12, IND | STANDARD),
    "ind_noise": ("Independent, noise-variance DSR", -0.04, IND | NOISE),
    "loop_std": ("Loop, standard DSR", 0.04, LOOP | STANDARD),
    "loop_noise": ("Loop, noise-variance DSR", 0.12, LOOP | NOISE),
}

def style_axes(ax):
    ax.tick_params(colors=MUTED, length=0)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(GRID)

def add_legend(fig, ax):
    # Matplotlib lists the nominal line first; move it last so each search gets its own column
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles[1:] + handles[:1], labels[1:] + labels[:1], loc="lower center", ncol=3,
               frameon=False, labelcolor=INK)

def false_pass_figure():
    df = pd.read_csv("results/summary/false_pass_rates.csv")
    df = df[df["step"] == STEP]
    out = Path("results/figures/false_pass_rates.png")
    out.parent.mkdir(parents=True, exist_ok=True)

    signals = sorted(df["n_signals"].unique())
    trials = sorted(df["n_trials"].unique())
    reps = int(df["reps"].iloc[0])

    fig, axes = plt.subplots(1, len(signals), figsize=(3.4 * len(signals), 4.6),
                             sharey=True, squeeze=False)
    for ax, n_sig in zip(axes[0], signals):
        for verdict, (label, dx, style) in SERIES.items():
            sub = df[(df["n_signals"] == n_sig) & (df["verdict"] == verdict)].sort_values("n_trials")
            x = [trials.index(n) + dx for n in sub["n_trials"]]
            rate = sub["false_pass_rate"]
            # clip: at 0 or 1 the Wilson bound can miss the rate by float rounding
            yerr = [(rate - sub["ci_low"]).clip(lower=0), (sub["ci_high"] - rate).clip(lower=0)]
            ax.errorbar(x, rate, yerr=yerr, markersize=7, linewidth=2,
                        elinewidth=1.5, capsize=3, label=label, **style)

        ax.axhline(NOMINAL, color=MUTED, linestyle=(0, (6, 4)), linewidth=1.5, zorder=1,
                   label=f"Nominal {NOMINAL:.0%}")
        ax.set_title(f"{n_sig} signals", fontsize=11, color=INK)
        ax.set_xticks(range(len(trials)), [str(n) for n in trials])
        ax.set_xlim(-0.4, len(trials) - 0.6)
        ax.set_xlabel("Number of trials", color=MUTED)
        style_axes(ax)

    # Leave a little room below zero so markers at a 0% rate aren't cut off
    top = axes[0, 0].get_ylim()[1]
    axes[0, 0].set_ylim(-0.03 * top, top)
    axes[0, 0].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    axes[0, 0].set_ylabel("False-pass rate (DSR > 0.95)", color=MUTED)
    fig.suptitle(f"False-pass rate on pure noise ({reps:,} reps, 95% Wilson intervals)",
                 fontsize=12, color=INK)
    add_legend(fig, axes[0, 0])
    fig.tight_layout(rect=(0, 0.11, 1, 1))
    fig.savefig(out, dpi=150)
    print(f"Saved {out}")

def load_power() -> pd.DataFrame:
    """Power by planted Sharpe, with the pure-noise false-pass rates as Sharpe 0."""
    null = pd.read_csv("results/summary/false_pass_rates.csv").rename(columns={"false_pass_rate": "power"})
    return pd.concat([null.assign(planted_sharpe=0.0), pd.read_csv("results/summary/power.csv")])

def power_panels(df: pd.DataFrame, row: str, panel_title: str, title: str, out: Path):
    """Pass rate against planted Sharpe: one column per signal count, one row per value of `row`."""
    out.parent.mkdir(parents=True, exist_ok=True)

    signals = sorted(df["n_signals"].unique())
    row_values = sorted(df[row].unique())
    sharpes = sorted(df["planted_sharpe"].unique())
    reps = int(df["reps"].iloc[0])

    height = 3.1 * len(row_values) + 1.2
    fig, axes = plt.subplots(len(row_values), len(signals), figsize=(3.4 * len(signals), height),
                             sharex=True, sharey=True, squeeze=False)
    for (i, value), (j, n_sig) in itertools.product(enumerate(row_values), enumerate(signals)):
        ax = axes[i, j]
        for verdict, (label, dx, style) in SERIES.items():
            sub = df[(df["n_signals"] == n_sig) & (df[row] == value)
                     & (df["verdict"] == verdict)].sort_values("planted_sharpe")
            rate = sub["power"]
            yerr = [(rate - sub["ci_low"]).clip(lower=0), (sub["ci_high"] - rate).clip(lower=0)]
            ax.errorbar(sub["planted_sharpe"] + dx, rate, yerr=yerr, markersize=6, linewidth=2,
                        elinewidth=1.5, capsize=3, label=label, **style)
        ax.axhline(NOMINAL, color=MUTED, linestyle=(0, (6, 4)), linewidth=1.5, zorder=1,
                   label=f"Nominal {NOMINAL:.0%}")
        ax.set_title(panel_title.format(signals=n_sig, value=value), fontsize=11, color=INK)
        ax.set_xticks(sharpes, ["0\n(noise)"] + [f"{s:g}" for s in sharpes[1:]])
        style_axes(ax)

    axes[0, 0].set_ylim(-0.03, 1.03)
    axes[0, 0].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for ax in axes[-1]:
        ax.set_xlabel("Planted annual Sharpe", color=MUTED)
    fig.supylabel("Pass rate (DSR > 0.95)", fontsize=10, color=MUTED)
    fig.suptitle(f"{title} ({reps:,} reps, 95% Wilson intervals)", fontsize=12, color=INK)
    add_legend(fig, axes[0, 0])
    fig.tight_layout(rect=(0, 0.518 / height, 1, 1))  # keep room for the legend
    fig.savefig(out, dpi=150)
    print(f"Saved {out}")

def power_figure():
    df = load_power()
    power_panels(df[df["step"] == STEP], "n_trials", "{signals} signals, {value} trials",
                 "Pass rate by planted edge", Path("results/figures/power.png"))

def power_step_figure():
    df = load_power()
    power_panels(df[df["n_trials"] == 500], "step", "{signals} signals, step {value:g}",
                 "Pass rate by planted edge and loop step, 500 trials", Path("results/figures/power_by_step.png"))

def step_figure():
    """False-pass rate against loop step size."""
    df = pd.read_csv("results/summary/false_pass_rates.csv")
    out = Path("results/figures/false_pass_by_step.png")
    out.parent.mkdir(parents=True, exist_ok=True)

    signals = sorted(df["n_signals"].unique())
    trials = sorted(df["n_trials"].unique())
    steps = sorted(df["step"].unique())
    reps = int(df["reps"].iloc[0])

    fig, axes = plt.subplots(len(trials), len(signals), figsize=(3.4 * len(signals), 3.1 * len(trials) + 1.2),
                             sharex=True, sharey=True, squeeze=False)
    for (i, n_tr), (j, n_sig) in itertools.product(enumerate(trials), enumerate(signals)):
        ax = axes[i, j]
        for verdict, (label, dx, style) in SERIES.items():
            sub = df[(df["n_signals"] == n_sig) & (df["n_trials"] == n_tr)
                     & (df["verdict"] == verdict)].sort_values("step")
            x = [steps.index(s) + dx for s in sub["step"]]
            rate = sub["false_pass_rate"]
            yerr = [(rate - sub["ci_low"]).clip(lower=0), (sub["ci_high"] - rate).clip(lower=0)]
            ax.errorbar(x, rate, yerr=yerr, markersize=6, linewidth=2,
                        elinewidth=1.5, capsize=3, label=label, **style)
        ax.axhline(NOMINAL, color=MUTED, linestyle=(0, (6, 4)), linewidth=1.5, zorder=1,
                   label=f"Nominal {NOMINAL:.0%}")
        ax.set_title(f"{n_sig} signals, {n_tr} trials", fontsize=11, color=INK)
        ax.set_xticks(range(len(steps)), [f"{s:g}" for s in steps])
        style_axes(ax)

    top = axes[0, 0].get_ylim()[1]
    axes[0, 0].set_ylim(-0.03 * top, top)
    axes[0, 0].yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    for ax in axes[-1]:
        ax.set_xlabel("Loop step size", color=MUTED)
    fig.supylabel("False-pass rate (DSR > 0.95)", fontsize=10, color=MUTED)
    fig.suptitle(f"False-pass rate by loop step size ({reps:,} reps, 95% Wilson intervals)",
                 fontsize=12, color=INK)
    add_legend(fig, axes[0, 0])
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(out, dpi=150)
    print(f"Saved {out}")

def mechanism_figure(n_signals: int = 40):
    """Winner's Sharpe against the DSR bars during a search on pure noise."""
    df = pd.read_csv("results/summary/mechanism.csv")
    df = df[df["n_signals"] == n_signals]
    out = Path("results/figures/mechanism.png")
    out.parent.mkdir(parents=True, exist_ok=True)

    panels = [
        ("independent", "Independent search: the bar keeps up", IND["color"],
         [("Both DSR bars", 300, "noise_bar", 0.09), ("Winner's Sharpe", 300, "winner", -0.13)]),
        ("loop", "Refine-the-winner loop: the bar falls behind", LOOP["color"],
         [("Winner's Sharpe", 215, "winner", 0.14), ("Noise DSR bar", 400, "noise_bar", 0.07),
          ("Standard DSR bar", 400, "standard_bar", -0.13)]),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(10.2, 4.4), sharey=True)
    for ax, (search, title, color, labels) in zip(axes, panels):
        sub = df[df["search"] == search].set_index("trial")
        ax.plot(sub.index, sub["noise_bar"], color=MUTED, linewidth=2, linestyle=(0, (2, 1.2)))
        ax.plot(sub.index, sub["standard_bar"], color=INK, linewidth=2)
        ax.plot(sub.index, sub["winner"], color=color, linewidth=2.5)
        for text, x, column, dy in labels:
            ax.text(x, sub.loc[x, column] + dy, text, ha="center", va="center", fontsize=10, color=INK)
        ax.set_title(title, fontsize=11, color=INK)
        ax.set_xlabel("Trials so far", color=MUTED)
        ax.set_xlim(0, 505)
        style_axes(ax)

    axes[0].set_ylim(0, 2.1)
    axes[0].set_ylabel("Annual Sharpe", color=MUTED)
    fig.suptitle(f"Search on pure noise, {n_signals} signals, loop step {STEP} (average of {int(df['reps'].iloc[0]):,} runs)",
                 fontsize=12, color=INK)
    fig.tight_layout()
    fig.savefig(out, dpi=150)
    print(f"Saved {out}")

def main():
    false_pass_figure()
    step_figure()
    power_figure()
    power_step_figure()
    mechanism_figure()

if __name__ == "__main__":
    main()
