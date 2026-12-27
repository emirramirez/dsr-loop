# Deflated Sharpe Ratio under Refine-the-Winner Search

## Research Question
When a refine-the-winner loop selects a strategy, how often does the standard Deflated Sharpe Ratio (DSR) certify a zero-edge strategy as significant, and does a simple noise-variance correction restore proper calibration?

## Why This Matters
The Deflated Sharpe Ratio (Bailey & López de Prado) is designed to penalize strategies that were selected from many trials. However, most published examples assume independent trials. In practice, researchers and automated systems often use adaptive search (keep refining the current best candidate). This project tests whether the standard DSR remains well-calibrated under that common workflow.

## Method
- **Signals**: lagged returns + momentum, volatility-scaled, with a strict no-lookahead constraint.
- **Search**:
  - Independent: each trial draws a fresh random weight vector.
  - Loop: refine-the-winner — new candidates are drawn near the current best.
- **Verdicts**:
  - Standard DSR (uses the measured cross-trial variance).
  - Noise DSR (replaces the measured variance with the pure-noise variance).
- All experiments are run on pure noise (no edge). A well-calibrated test should stay near 5% false positives.

## Results (Pure Noise, 20 reps)

| Signals | Trials | Independent DSR | Loop DSR (std) | Loop DSR (noise) |
|---------|--------|-----------------|----------------|------------------|
| 4       | 100    | 0.37            | 0.63           | 0.46             |
| 4       | 500    | 0.31            | 0.68           | 0.47             |
| 12      | 100    | 0.46            | 0.65           | 0.49             |
| 12      | 500    | 0.43            | 0.70           | 0.50             |

The refine-the-winner loop consistently inflates the standard DSR. Using the pure-noise variance instead of the measured variance largely restores calibration.

![DSR by trials](results/figures/dsr_by_trials.png)

## Limitations
- Only one strategy family (linear combination of lagged returns and momentum).
- Only one simple loop (additive Gaussian noise around the current best).
- No transaction costs.
- Pure noise only — planted-edge power curves are not yet included.
- Sign randomization of real data is not yet implemented.

## How to Reproduce
```bash
uv sync
uv run pytest
uv run python -m dsrloop.runner
uv run python -m dsrloop.figures
```

## References
Bailey, D. H., & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality. *Journal of Portfolio Management*, 40(5), 94–107. https://doi.org/10.3905/jpm.2014.40.5.094
