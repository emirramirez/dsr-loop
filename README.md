# Deflated Sharpe Ratio under Refine-the-Winner Search

## Research Question
When a refine-the-winner loop selects a strategy, how often does the standard Deflated Sharpe Ratio (DSR) certify a zero-edge strategy as significant, and does a simple noise-variance correction restore proper calibration?

## Why This Matters
The Deflated Sharpe Ratio (Bailey & López de Prado) is designed to penalize strategies that were selected from many trials. However, most published examples assume independent trials. In practice, researchers and automated systems often use adaptive search (keep refining the current best candidate). This project tests whether the standard DSR remains well-calibrated under that common workflow.

## Method
- **Signals**: lagged returns + momentum, volatility-scaled, with a strict no-lookahead constraint.
- **Search**:
  - Independent: each trial draws a fresh random weight vector.
  - Loop: refine-the-winner - new candidates are drawn near the current best.
- **Verdicts**:
  - Standard DSR (uses the measured cross-trial variance).
  - Noise DSR (replaces the measured variance with the pure-noise variance).
- False-pass rates are measured on pure noise (no edge) and compared with the nominal 5% implied by the 0.95 threshold. Power is measured on returns with a planted edge.

## Results (Pure Noise, 1000 reps, Loop Step 0.3)

False-pass rate: the share of reps where DSR > 0.95 even though no edge exists. Brackets are 95% Wilson intervals, in percent.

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
- **At a loop step of 0.3, the refine-the-winner loop breaks the standard DSR.** False passes exceed 5% in every cell and grow with both signals and trials, reaching 48.6% at 40 signals and 500 trials.
- **These rates depend on the step size, and only 0.3 has been measured.** With a very large step the loop turns into independent search, which never passed, so the inflation must shrink at some point as the step grows. Rates at other steps are still unknown.
- **At this step, the noise-variance correction works only for simple strategies.** It keeps the measured rate below 5% at 4 and 12 signals (at 12 signals and 500 trials the interval just reaches 5.1%), but fails at 40 signals: 9.3% at 100 trials and 32.4% at 500.
- **Independent search never passed** in 1000 reps of any cell. The DSR asks the best trial to beat the *expected maximum* Sharpe by a further 1.645 standard errors, which truly independent trials do only about 0.1% of the time. The test is therefore much stricter than 5% under independent search, and the loop's inflation is larger than a comparison with 5% suggests.

## Power (Planted Edge, 1000 reps)

Same grid and loop step (0.3), but the returns carry a constant upward drift with an annual Sharpe of 1, 2 or 3. Power is the share of reps where DSR > 0.95. Each cell lists power at planted Sharpe 1 / 2 / 3; 95% Wilson intervals (at most about ±3 points) are in `results/summary/power.csv`.

| Signals | Trials | Independent, standard DSR | Loop, standard DSR | Loop, noise DSR |
|---------|--------|---------------------------|--------------------|-----------------|
| 4 | 100 | 0.0% / 0.0% / 0.0% | 7.1% / 15.1% / 39.3% | 0.9% / 5.9% / 40.0% |
| 4 | 500 | 0.0% / 0.0% / 0.0% | 9.0% / 21.8% / 58.2% | 0.4% / 3.8% / 35.1% |
| 12 | 100 | 0.0% / 0.0% / 0.0% | 18.7% / 46.8% / 62.1% | 4.9% / 56.1% / 98.6% |
| 12 | 500 | 0.0% / 0.0% / 0.0% | 36.2% / 71.0% / 87.4% | 6.7% / 57.1% / 98.7% |
| 40 | 100 | 0.0% / 0.0% / 0.0% | 19.8% / 45.5% / 62.4% | 11.3% / 53.3% / 96.0% |
| 40 | 500 | 0.0% / 0.0% / 0.0% | 52.5% / 75.3% / 93.1% | 36.8% / 79.7% / 99.4% |

![Pass rate by planted edge](results/figures/power.png)

- **The noise DSR at 4 and 12 signals is the only loop verdict that keeps false passes below 5%, and it has useful power only for large edges.** At 12 signals it passes 56-57% of the time at Sharpe 2 and 99% at Sharpe 3, but only 5-7% at Sharpe 1.
- **High pass rates at 40 signals are not evidence of skill.** At 500 trials the noise DSR passes 99.4% of the time at Sharpe 3, but it also passes 32.4% of the time on pure noise.
- **Independent search has no power under the standard DSR.** A real edge spreads the trial Sharpes apart, which raises the measured variance and so the bar. In a separate 100-rep check (Sharpe 3, 12 signals, 500 trials), the average bar was 5.5 while the best trial averaged 3.0.
- **The strategies can reach only part of the planted edge.** The planted Sharpe belongs to an always-long position, but these strategies switch between long and short. The best reachable Sharpe is about 0.2 / 0.6 / 1.4 with 4 signals and 0.5 / 1.7 / 2.9 with 12 or 40, so low power at Sharpe 1 is partly a limit of the strategies, not only of the DSR.

## Related Work
- **Variance dilution.** Gençay (2026) puts the deflated bar inside an LLM strategy search and shows that mediocre near-duplicate trials can lower it, because the measured variance falls faster than the trial count raises the bar. One proposed defence is a fixed floor on the variance. The noise DSR here is a similar idea: it swaps the measured variance for a fixed pure-noise value. The setting differs, since this project applies the DSR once, after the search ends.
- **Deflate by bits.** Sobti (2026) argues that counting trials is the wrong correction for adaptive search. What matters is how much information the validation data reveals to the searcher, and the proposed remedy is a sealed holdout that returns only pass or fail. That fits the 40-signal result here, where fixing the variance but still counting trials was not enough. This project does not test that remedy.

## Limitations
- Only one strategy family (linear combination of lagged returns and momentum).
- Only one simple loop (additive Gaussian noise around the current best), at one step size (0.3) and up to 500 trials.
- No transaction costs.
- The planted edge is a constant drift, which these strategies can only partly capture. Other kinds of edge are not tested.
- Sign randomization of real data is not yet implemented.

## How to Reproduce
```bash
uv sync
uv run pytest
uv run python -m dsrloop.runner
uv run python -m dsrloop.power
uv run python -m dsrloop.figures
```

## References
Bailey, D. H., & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality. *Journal of Portfolio Management*, 40(5), 94–107. https://doi.org/10.3905/jpm.2014.40.5.094

Gençay, E. (2026). Can a search hold its own bar? In-loop deflation and its exploits in autonomous strategy discovery. arXiv:2611.14539. https://arxiv.org/abs/2611.14539

Sobti, S. S. (2026). Deflate by Bits, Not Trials: Why Query-Counted Deflated Sharpe Ratios Fail Under Adaptive Search, and a Sealed-Holdout Remedy. SSRN Working Paper 7557458. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7557458
