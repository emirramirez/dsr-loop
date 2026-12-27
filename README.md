# Deflated Sharpe Ratio under Refine-the-Winner Search

## Summary
Searching many strategies and keeping the best one can make pure noise look like skill. The Deflated Sharpe Ratio (DSR) is meant to correct for that. This project simulates two kinds of search, independent random draws and a loop that keeps refining the current winner, and measures how often the selected strategy passes DSR > 0.95 with and without a real edge.

- **Whether refining the winner helps depends on the edge and the step size.** These comparisons set cutoffs so that every search passes 5% of pure noise. For a constant-drift edge, the loop never reliably beat independent search with a noise-based variance. For an edge built from the signals themselves, the loop did better at the largest step tested (1.0), by up to 15 points with 40 signals, but usually did worse at smaller steps.
- **The loop can break the standard DSR.** It certified pure noise up to 48.6% of the time, depending on the step size, the number of signals and the number of trials.
- **Using the pure-noise variance only partly fixes the loop.** False passes stay below 5% with 4 or 12 signals, but reach 32.4% with 40. With independent search they are at most 0.2% in every case.
- **A 0.95 cutoff does not mean 5% false passes.** The right cutoff depends on the search, and finding it means replaying the whole search on noise.
- **A one-look holdout is well calibrated but finds fewer real edges.** Searching on the first 750 days and testing the winner once on the last 500 passed pure noise 3.7-6.3% of the time. At planted Sharpes of 2 and 3 it found the edge 3 to 35 points less often than the noise DSR on all the data with the right cutoff.

These results come from simulated returns, one family of strategies, one simple loop and two kinds of edge (a constant drift and a signal-based edge).

Full tables, figures and discussion are in [RESULTS.md](RESULTS.md).

## How It Works
- **Strategies:** a weighted sum of lagged returns and momentum signals decides whether to be long or short each day, using only past returns.
- **Independent search:** every trial draws fresh random weights.
- **Loop:** every trial takes a random step from the best weights so far.
- **Step size:** the loop adds random noise, multiplied by step / √signals, to each of the best weights, then rescales the weights to length 1. Dividing by √signals keeps the size of the move about the same however many signals there are. At step 0.1 the move is about a tenth as long as the weights themselves, and at step 1.0 it is about as long.
- **Standard DSR:** sets its bar from the spread of the trial Sharpes. The **noise DSR** uses the spread expected on pure noise instead, estimated by simulation. [Dehkordi et al. (2026)](https://arxiv.org/abs/2611.03985) get theirs from a formula.

## Why the Loop Breaks the DSR

![DSR bar and winner's Sharpe during a search](results/figures/mechanism.png)

In the loop, new trials cluster around the current winner, so their spread stays small. The standard bar still rises, but too slowly, and the winner climbs past it. With independent search the bar keeps up.

## False Passes on Pure Noise

![False-pass rate by loop step size](results/figures/false_pass_by_step.png)

## Does Refining Find More Real Edges?

Power of the noise DSR at a planted Sharpe of 2, with 500 trials and each cutoff set so that 5% of pure-noise runs pass:

| Edge | Signals | Independent | Loop, step 0.1 | Loop, step 0.3 | Loop, step 1.0 |
|------|---------|-------------|----------------|----------------|----------------|
| Constant drift | 4 | 21.2% | 13.3% | 20.0% | 19.2% |
| Constant drift | 12 | 77.9% | 48.5% | 61.6% | 73.6% |
| Constant drift | 40 | 62.0% | 33.5% | 44.3% | 56.1% |
| Signal-based | 4 | 89.2% | 48.9% | 84.5% | 89.5% |
| Signal-based | 12 | 65.8% | 35.3% | 59.5% | 71.5% |
| Signal-based | 40 | 20.5% | 14.8% | 23.0% | 27.5% |

## How to Reproduce
Run these in order. They take about 20 minutes on 8 cores. The raw results (about 26 MB) are written to `results/raw/` and are not committed.

```bash
uv sync
uv run pytest
uv run python -m dsrloop.runner
uv run python -m dsrloop.power
uv run python -m dsrloop.power signal
uv run python -m dsrloop.matched
uv run python -m dsrloop.mechanism
uv run python -m dsrloop.holdout
uv run python -m dsrloop.figures
```
