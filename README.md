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
- All experiments are run on pure noise (no edge). False-pass rates are compared with the nominal 5% implied by the 0.95 threshold.

## Results (Pure Noise, 1000 reps)

False-pass rate: the share of reps where DSR > 0.95 even though no edge exists. Brackets are 95% Wilson intervals, in percent. Loop step size is 0.3.

| Signals | Trials | Independent, standard DSR | Loop, standard DSR | Loop, noise DSR |
|---------|--------|---------------------------|--------------------|-----------------|
| 4 | 100 | 0.0% (0.0–0.4) | 6.6% (5.2–8.3) | 0.6% (0.3–1.3) |
| 4 | 500 | 0.0% (0.0–0.4) | 8.1% (6.6–10.0) | 0.3% (0.1–0.9) |
| 12 | 100 | 0.0% (0.0–0.4) | 13.4% (11.4–15.7) | 2.4% (1.6–3.5) |
| 12 | 500 | 0.0% (0.0–0.4) | 27.5% (24.8–30.3) | 3.7% (2.7–5.1) |
| 40 | 100 | 0.0% (0.0–0.4) | 19.9% (17.5–22.5) | 9.3% (7.7–11.3) |
| 40 | 500 | 0.0% (0.0–0.4) | 48.6% (45.5–51.7) | 32.4% (29.6–35.4) |

![False-pass rate by number of trials](results/figures/false_pass_rates.png)

### Conclusion
- **The refine-the-winner loop breaks the standard DSR.** False passes exceed 5% in every cell and grow with both signals and trials, reaching 48.6% at 40 signals and 500 trials.
- **The noise-variance correction works only for simple strategies.** It keeps the measured rate below 5% at 4 and 12 signals (at 12 signals and 500 trials the interval just reaches 5.1%), but fails at 40 signals: 9.3% at 100 trials and 32.4% at 500.
- **Independent search never passed** in 1000 reps of any cell. The DSR asks the best trial to beat the *expected maximum* Sharpe by a further 1.645 standard errors, which truly independent trials do only about 0.1% of the time. The test is therefore much stricter than 5% under independent search, and the loop's inflation is larger than a comparison with 5% suggests.

## Limitations
- Only one strategy family (linear combination of lagged returns and momentum).
- Only one simple loop (additive Gaussian noise around the current best), at one step size (0.3) and up to 500 trials.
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
