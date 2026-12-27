"""Power at equal false-pass rates, computed from the saved grids (no new simulations)."""
import numpy as np
import pandas as pd
from .config import rng_for
from .power import EDGES
from .runner import RESULTS, SUMMARY, VERDICTS

RATES = [0.05, 0.01]
BASELINE = VERDICTS.index("ind_noise")
CELL = ["n_signals", "n_trials", "step"]

def matched_power(null: np.ndarray, planted: np.ndarray, rate: float) -> tuple[np.ndarray, np.ndarray]:
    """
    null, planted: DSRs of shape (..., reps, verdicts)
    Returns the cutoff that a share `rate` of null reps exceed, and the share of planted reps above it.
    """
    reps = null.shape[-2]
    cutoff = np.sort(null, axis=-2)[..., reps - 1 - round(rate * reps), :]
    return cutoff, (planted > cutoff[..., None, :]).mean(axis=-2)

def bootstrap_power(null: np.ndarray, planted: np.ndarray, rate: float, rng: np.random.Generator,
                    n_boot: int = 2000, batch: int = 250) -> np.ndarray:
    """Resample null and planted reps, so intervals include the uncertainty in the cutoff.
    Whole reps are resampled, which keeps the verdicts paired on the same returns."""
    draws = []
    for _ in range(n_boot // batch):
        i = rng.integers(0, len(null), (batch, len(null)))
        j = rng.integers(0, len(planted), (batch, len(planted)))
        draws.append(matched_power(null[i], planted[j], rate)[1])
    return np.concatenate(draws)

def main():
    null = {key: g[VERDICTS].to_numpy() for key, g in pd.read_csv(RESULTS / "grid.csv").groupby(CELL)}
    rng = rng_for(20)

    rows = []
    for edge, suffix in EDGES.items():
        planted = pd.read_csv(RESULTS / f"power_grid{suffix}.csv").groupby(["planted_sharpe", *CELL])
        for (planted_sharpe, *cell), g in planted:
            dsr = g[VERDICTS].to_numpy()
            for rate in RATES:
                cutoff, power = matched_power(null[tuple(cell)], dsr, rate)
                boot = bootstrap_power(null[tuple(cell)], dsr, rate, rng)
                gain = boot - boot[:, [BASELINE]]
                low, high = np.quantile(boot, [0.025, 0.975], axis=0)
                gain_low, gain_high = np.quantile(gain, [0.025, 0.975], axis=0)
                for i, verdict in enumerate(VERDICTS):
                    rows.append({
                        "edge": edge, "false_pass_rate": rate, "planted_sharpe": planted_sharpe,
                        **dict(zip(CELL, cell)), "verdict": verdict, "cutoff": cutoff[i],
                        "power": power[i], "ci_low": low[i], "ci_high": high[i],
                        "gain_vs_ind_noise": power[i] - power[BASELINE],
                        "gain_low": gain_low[i], "gain_high": gain_high[i],
                    })

    out = SUMMARY / "matched_power.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"Saved {out}")

if __name__ == "__main__":
    main()
