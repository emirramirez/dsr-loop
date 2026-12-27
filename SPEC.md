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