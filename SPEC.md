# SPEC.md — Deflated Sharpe Ratio under Refine-the-Winner Search

## Research Question
When a refine-the-winner loop selects a strategy, how often does DSR > 0.95 certify zero edge, which input causes the failure, and when does a simple correction restore the ~5% false-positive rate without killing real edges?

## Hypotheses
1. Independent search will stay near the 5% false-positive rate.
2. The refine-the-winner loop will produce substantially higher false-positive rates under the standard DSR.
3. Replacing the measured cross-trial variance with the pure-noise variance will largely restore the 5% rate for simple strategies, but will fail for more flexible ones.
4. A one-look holdout will stay well-calibrated but have low power.
5. Replaying the full search on null data will give the best power/false-positive tradeoff.

## Parameter Grid
- Signals: 4, 12, 40
- Trials: 100, 500, 2000 (run 2000 once, slice the log)
- Step sizes: 0.1, 0.3, 1.0 (loop only)
- Planted annualized Sharpes: 1.0, 2.0, 3.0
- Markets: null, planted, sign-flipped real data

## Success Criteria for Task 1
- SPEC.md is committed.
- DSR reference tests pass to four decimal places.
- `uv run pytest` passes on a fresh clone.

## What Changed
The plan above is as first written. The finished study differs in these ways:

- **Trials** stop at 500. The 2000-trial runs were not done.
- **Markets** are simulated only. Sign-flipped real data was not tested.
- **Planted edges** come in two kinds: a constant drift, and a signal-based edge that follows a hidden strategy.
- **Loop step** is divided by √signals, so one step size means the same thing at 4, 12 and 40 signals.
- **Power** is also compared with cutoffs set so that every search passes 5% of pure noise, because the 0.95 cutoff gives each search a different false-pass rate.
- **Holdout** is the last 500 of 1,250 days, used once.

How the hypotheses turned out:

1. Wrong. Independent search passes pure noise at most 0.2% of the time, far below 5%.
2. Mostly right. The standard DSR passes up to 48.6% of pure noise in the loop, but the rate depends on the step size, signals and trials.
3. Partly right. The noise variance keeps the loop below 5% at 4 and 12 signals. At 40 signals it reaches 32.4%.
4. Right about calibration (3.7-6.3% false passes). Power is lower than the matched DSR at Sharpe 2 and 3, but not always low: up to 94% at Sharpe 3.
5. Partly tested. Cutoffs from replaying the search on noise beat the holdout in every cell at Sharpe 2 and 3.
