# Deflated Sharpe Ratio under Refine-the-Winner Search

## Summary
Searching many strategies and keeping the best one can make pure noise look like skill. The Deflated Sharpe Ratio (DSR) is meant to correct for that. This project simulates two kinds of search, independent random draws and a loop that keeps refining the current winner, and measures how often the selected strategy passes DSR > 0.95 with and without a real edge.

- **Whether refining the winner helps depends on the edge and the step size.** These comparisons set cutoffs so that every search passes 5% of pure noise. For a constant-drift edge, the loop never reliably beat independent search with a noise-based variance. For an edge built from the signals themselves, the loop did better at the largest step tested (1.0), by up to 15 points with 40 signals, but usually did worse at smaller steps.
- **The loop can break the standard DSR.** It certified pure noise up to 48.6% of the time, depending on the step size, the number of signals and the number of trials.
- **Using the pure-noise variance only partly fixes the loop.** False passes stay below 5% with 4 or 12 signals, but reach 32.4% with 40. With independent search they are at most 0.2% in every case.
- **A 0.95 cutoff does not mean 5% false passes.** The right cutoff depends on the search, and finding it means replaying the whole search on noise.

These results come from simulated returns, one family of strategies, one simple loop and two kinds of edge (a constant drift and a signal-based edge).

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
- False-pass rates are measured on pure noise (no edge) and compared with the nominal 5% implied by the 0.95 threshold. Power is measured on returns with a planted edge: a constant drift, or a signal-based edge that follows a hidden strategy.

## Results (Pure Noise, 1000 reps)

False-pass rate: the share of reps where DSR > 0.95 even though no edge exists. Brackets are 95% Wilson intervals, in percent. The loop step here is 0.3.

| Signals | Trials | Independent, standard DSR | Independent, noise DSR | Loop, standard DSR | Loop, noise DSR |
|---------|--------|---------------------------|------------------------|--------------------|-----------------|
| 4 | 100 | 0.0% (0.0–0.4) | 0.2% (0.1–0.7) | 6.6% (5.2–8.3) | 0.6% (0.3–1.3) |
| 4 | 500 | 0.0% (0.0–0.4) | 0.1% (0.0–0.6) | 8.1% (6.6–10.0) | 0.3% (0.1–0.9) |
| 12 | 100 | 0.0% (0.0–0.4) | 0.1% (0.0–0.6) | 13.4% (11.4–15.7) | 2.4% (1.6–3.5) |
| 12 | 500 | 0.0% (0.0–0.4) | 0.1% (0.0–0.6) | 27.5% (24.8–30.3) | 3.7% (2.7–5.1) |
| 40 | 100 | 0.0% (0.0–0.4) | 0.2% (0.1–0.7) | 19.9% (17.5–22.5) | 9.3% (7.7–11.3) |
| 40 | 500 | 0.0% (0.0–0.4) | 0.0% (0.0–0.4) | 48.6% (45.5–51.7) | 32.4% (29.6–35.4) |

![False-pass rate by number of trials](results/figures/false_pass_rates.png)

### Step Size

The table and figure above use a loop step of 0.3. This one compares steps of 0.1 / 0.3 / 1.0 in each cell. Independent search has no step, so it is left out. Intervals (at most about ±3 points) are in `results/summary/false_pass_rates.csv`.

| Signals | Trials | Loop, standard DSR | Loop, noise DSR |
|---------|--------|--------------------|-----------------|
| 4 | 100 | 8.2% / 6.6% / 0.1% | 0.1% / 0.6% / 0.5% |
| 4 | 500 | 9.8% / 8.1% / 0.0% | 0.3% / 0.3% / 0.3% |
| 12 | 100 | 11.0% / 13.4% / 1.8% | 0.1% / 2.4% / 0.9% |
| 12 | 500 | 16.7% / 27.5% / 1.7% | 0.2% / 3.7% / 1.2% |
| 40 | 100 | 14.3% / 19.9% / 7.0% | 1.3% / 9.3% / 6.3% |
| 40 | 500 | 26.5% / 48.6% / 22.6% | 3.7% / 32.4% / 11.5% |

![False-pass rate by loop step size](results/figures/false_pass_by_step.png)

### Conclusion
- **The refine-the-winner loop can break the standard DSR, and how badly depends on the step size.** At steps 0.1 and 0.3, false passes exceed 5% in every cell, reaching 48.6% at step 0.3 with 40 signals and 500 trials. At step 1.0 the standard DSR stays below 5% at 4 and 12 signals, but still reaches 22.6% at 40 signals and 500 trials.
- **At 12 and 40 signals, the middle step is the worst of the three.** The one weak case is the standard DSR at 12 signals and 100 trials, where the intervals for steps 0.1 and 0.3 overlap. A likely reason is that small steps find weaker winners, while large steps behave more like independent search. At 40 signals and 500 trials, the best Sharpe found averages 1.29 / 1.92 / 1.82 at steps 0.1 / 0.3 / 1.0.
- **For the loop, the noise-variance correction holds for simple strategies at every step tested, but not reliably at 40 signals.** At 4 and 12 signals the measured rate stays below 5%. At 40 signals it stays below 5% only at step 0.1 (1.3% and 3.7%), and reaches 32.4% at step 0.3 and 11.5% at step 1.0. In two cells just under 5% (12 signals at step 0.3 and 40 signals at step 0.1, both with 500 trials), the interval reaches 5.1%.
- **Independent search almost never passes on pure noise.** The standard DSR never passed in 1000 reps of any cell, and the noise DSR passed at most 0.2% of the time, even at 40 signals. The DSR asks the best trial to beat the *expected maximum* Sharpe by a further 1.645 standard errors, which truly independent trials do only about 0.1% of the time. The test is therefore much stricter than 5% under independent search, and the loop's inflation is larger than a comparison with 5% suggests.

## Power (Constant-Drift Edge, 1000 reps)

Same grid and loop step (0.3), but the returns carry a constant upward drift with an annual Sharpe of 1, 2 or 3. Power is the share of reps where DSR > 0.95. Each cell lists power at planted Sharpe 1 / 2 / 3; 95% Wilson intervals (at most about ±3 points) are in `results/summary/power.csv`.

| Signals | Trials | Independent, standard DSR | Independent, noise DSR | Loop, standard DSR | Loop, noise DSR |
|---------|--------|---------------------------|------------------------|--------------------|-----------------|
| 4 | 100 | 0.0% / 0.0% / 0.0% | 0.6% / 2.5% / 32.0% | 7.1% / 15.1% / 39.3% | 0.9% / 5.9% / 40.0% |
| 4 | 500 | 0.0% / 0.0% / 0.0% | 0.2% / 1.3% / 26.2% | 9.0% / 21.8% / 58.2% | 0.4% / 3.8% / 35.1% |
| 12 | 100 | 0.0% / 0.0% / 0.0% | 1.5% / 39.9% / 96.9% | 18.7% / 46.8% / 62.1% | 4.9% / 56.1% / 98.6% |
| 12 | 500 | 0.0% / 0.0% / 0.0% | 0.9% / 32.8% / 95.5% | 36.2% / 71.0% / 87.4% | 6.7% / 57.1% / 98.7% |
| 40 | 100 | 0.0% / 0.0% / 0.0% | 0.4% / 23.8% / 88.6% | 19.8% / 45.5% / 62.4% | 11.3% / 53.3% / 96.0% |
| 40 | 500 | 0.0% / 0.0% / 0.0% | 0.2% / 22.1% / 89.2% | 52.5% / 75.3% / 93.1% | 36.8% / 79.7% / 99.4% |

![Pass rate by planted edge](results/figures/power.png)

- **At this step, the noise DSR at 4 and 12 signals is the only loop verdict that keeps false passes below 5%, and it has useful power only for large edges.** At 12 signals it passes 56-57% of the time at Sharpe 2 and 99% at Sharpe 3, but only 5-7% at Sharpe 1.
- **High pass rates at 40 signals are not evidence of skill.** At 500 trials the noise DSR passes 99.4% of the time at Sharpe 3, but it also passes 32.4% of the time on pure noise.
- **Independent search has no power under the standard DSR.** A real edge spreads the trial Sharpes apart, which raises the measured variance and so the bar. In a separate 100-rep check (Sharpe 3, 12 signals, 500 trials), the average bar was 5.5 while the best trial averaged 3.0.
- **With the noise variance, independent search stays safe at every signal count and finds large edges at 12 and 40 signals.** At Sharpe 3 it passes 96-97% of the time at 12 signals and 89% at 40, with false passes of at most 0.2%. It is weaker on smaller edges: at Sharpe 2 it passes 33-40% of the time at 12 signals and 22-24% at 40. At this step the loop passes more often at Sharpe 2, but it also passes more often on pure noise, so see the comparison at equal false-pass rates below.
- **The strategies can reach only part of the planted edge.** The planted Sharpe belongs to an always-long position, but these strategies switch between long and short. The best reachable Sharpe is about 0.2 / 0.6 / 1.4 with 4 signals and 0.5 / 1.7 / 2.9 with 12 or 40, so low power at Sharpe 1 is partly a limit of the strategies, not only of the DSR.

### Power by Step Size

The results above use a loop step of 0.3. This table shows the loop's power at steps 0.1 / 0.3 / 1.0. Sharpe 1 is in `results/summary/power.csv`: the pass rate there is never more than 9 points above the rate on pure noise. Independent search has no step, so its results are the same as in the table above.

| Signals | Trials | Standard DSR, Sharpe 2 | Noise DSR, Sharpe 2 | Standard DSR, Sharpe 3 | Noise DSR, Sharpe 3 |
|---------|--------|------------------------|---------------------|------------------------|---------------------|
| 4 | 100 | 15.2 / 15.1 / 0.4% | 1.6 / 5.9 / 5.8% | 33.1 / 39.3 / 1.9% | 14.2 / 40.0 / 44.4% |
| 4 | 500 | 19.6 / 21.8 / 0.0% | 1.1 / 3.8 / 3.3% | 37.9 / 58.2 / 0.2% | 13.8 / 35.1 / 34.9% |
| 12 | 100 | 37.5 / 46.8 / 12.1% | 21.4 / 56.1 / 59.9% | 50.4 / 62.1 / 25.5% | 76.1 / 98.6 / 99.0% |
| 12 | 500 | 46.7 / 71.0 / 4.9% | 24.8 / 57.1 / 54.0% | 63.9 / 87.4 / 11.7% | 83.7 / 98.7 / 99.0% |
| 40 | 100 | 28.5 / 45.5 / 29.2% | 13.7 / 53.3 / 59.9% | 45.7 / 62.4 / 58.2% | 55.9 / 96.0 / 98.7% |
| 40 | 500 | 42.9 / 75.3 / 58.3% | 29.4 / 79.7 / 72.0% | 61.6 / 93.1 / 87.7% | 78.8 / 99.4 / 98.9% |

![Pass rate by planted edge and loop step](results/figures/power_by_step.png)

- **At 12 signals, step 1.0 is the best of the three for the noise DSR.** It has about the same power as step 0.3 (54-60% at Sharpe 2, 99% at Sharpe 3) with fewer false passes (0.9-1.2% against 2.4-3.7%).
- **Step 0.1 avoids false passes partly by finding less.** At 12 signals its noise DSR power at Sharpe 2 is only 21-25%, because small steps find weaker winners. It is the only step that keeps the noise DSR below 5% false passes at 40 signals, but power there is 14-29% at Sharpe 2 and 56-79% at Sharpe 3.
- **The standard DSR's low false-pass rate at step 1.0 does not make it useful.** At 4 and 12 signals it finds at most about 12% of Sharpe 2 edges and 26% of Sharpe 3 edges, and more trials make it worse.

### Power at Equal False-Pass Rates

The 0.95 cutoff gives each verdict a different false-pass rate, so the power figures above are not directly comparable. Here each verdict gets its own cutoff in each cell, set so that exactly 5% of the pure-noise reps pass. The table shows the noise DSR; the loop is at steps 0.1 / 0.3 / 1.0. Bootstrap intervals (at most about ±6 points here), the standard DSR and a 1% version are in `results/summary/matched_power.csv`.

#### Constant-Drift Edge

| Signals | Trials | Independent, Sharpe 2 | Loop, Sharpe 2 | Independent, Sharpe 3 | Loop, Sharpe 3 |
|---------|--------|-----------------------|----------------|-----------------------|----------------|
| 4 | 100 | 20.0% | 13.0 / 20.1 / 21.2% | 70.2% | 41.3 / 65.4 / 71.3% |
| 4 | 500 | 21.2% | 13.3 / 20.0 / 19.2% | 71.4% | 46.0 / 66.3 / 69.0% |
| 12 | 100 | 79.3% | 46.5 / 65.2 / 74.5% | 99.8% | 83.7 / 99.0 / 99.6% |
| 12 | 500 | 77.9% | 48.5 / 61.6 / 73.6% | 99.8% | 90.9 / 99.1 / 99.7% |
| 40 | 100 | 60.2% | 25.6 / 44.9 / 57.1% | 98.3% | 67.9 / 95.4 / 98.4% |
| 40 | 500 | 62.0% | 33.5 / 44.3 / 56.1% | 99.0% | 81.6 / 95.5 / 98.2% |

- **On a constant drift, the loop is never reliably better than independent search with the noise DSR.** That holds for both loop verdicts in every cell, at 5% and at 1%. At Sharpe 2 and 3 with 12 or 40 signals, the loop is clearly worse at steps 0.1 and 0.3 and close to equal at step 1.0.
- **The loop's higher pass rates at the 0.95 cutoff came with its extra false passes.** A likely reason is that refining the winner fits noise about as well as it fits this edge. At 12 signals and 500 trials, the loop at step 1.0 raises the average best Sharpe by 0.29 on pure noise and by 0.24 at a planted Sharpe of 2.
- **No single cutoff works for every search.** The noise DSR cutoff that gives 5% false passes is 0.66-0.77 for independent search, but ranges from 0.57 to 0.997 for the loop. In practice, finding it means replaying the whole search on noise.

#### Signal-Based Edge

Here the edge comes from the signals themselves. Each day's return is c times the position (+1 or -1) of a hidden strategy, plus noise. The hidden strategy uses random weights on the same signals the searches use, drawn fresh for each rep, and c is set so that it has an annual Sharpe of 1, 2 or 3. Unlike the drift, this edge is fully within reach of the searches. The method and the noise cutoffs are the same as above.

| Signals | Trials | Independent, Sharpe 2 | Loop, Sharpe 2 | Independent, Sharpe 3 | Loop, Sharpe 3 |
|---------|--------|-----------------------|----------------|-----------------------|----------------|
| 4 | 100 | 85.0% | 41.4 / 78.6 / 89.7% | 99.9% | 63.5 / 97.2 / 100.0% |
| 4 | 500 | 89.2% | 48.9 / 84.5 / 89.5% | 99.9% | 75.4 / 99.1 / 99.8% |
| 12 | 100 | 61.2% | 29.1 / 51.1 / 65.9% | 92.3% | 48.2 / 85.2 / 95.9% |
| 12 | 500 | 65.8% | 35.3 / 59.5 / 71.5% | 96.5% | 61.0 / 93.4 / 98.3% |
| 40 | 100 | 18.9% | 9.8 / 16.9 / 23.5% | 43.1% | 19.0 / 38.3 / 53.8% |
| 40 | 500 | 20.5% | 14.8 / 23.0 / 27.5% | 50.1% | 29.9 / 56.1 / 65.2% |

- **At step 1.0, the loop beats independent search on this edge.** With the noise DSR it is reliably better in 7 of the 12 cells at Sharpe 2 and 3, and reliably worse in none. The largest gains are at 40 signals and Sharpe 3: 10.7 points at 100 trials and 15.1 at 500. At Sharpe 1 there is no reliable difference.
- **Smaller steps usually lose.** Step 0.1 is reliably worse in all 12 of those cells and step 0.3 in 8, although step 0.3 closes the gap at 40 signals and 500 trials.
- **The standard DSR does not benefit.** With it, the loop is never reliably better than independent search with the noise DSR, at any step.
- **A likely reason is that random draws rarely land near the hidden weights when there are many signals, while refining can move toward them.** At 40 signals and 500 trials, the loop at step 1.0 raises the average best Sharpe by 0.70 at Sharpe 3, against 0.49 on pure noise. On the constant drift it raises it by only 0.47.

## Related Work
- **Variance dilution.** Gençay (2026) puts the deflated bar inside an LLM strategy search and shows that mediocre near-duplicate trials can lower it, because the measured variance falls faster than the trial count raises the bar. One proposed defence is a fixed floor on the variance. The noise DSR here is a similar idea: it swaps the measured variance for a fixed pure-noise value. The setting differs, since this project applies the DSR once, after the search ends.
- **Deflate by bits.** Sobti (2026) argues that counting trials is the wrong correction for adaptive search. What matters is how much information the validation data reveals to the searcher, and the proposed remedy is a sealed holdout that returns only pass or fail. That fits the 40-signal result here at steps 0.3 and 1.0, where fixing the variance but still counting trials was not enough. The same correction did hold at 40 signals under independent search, which points to the adaptive search as the cause. This project does not test that remedy.

## Limitations
- Only one strategy family (linear combination of lagged returns and momentum).
- Only one simple loop (additive Gaussian noise around the current best), at three step sizes (0.1, 0.3 and 1.0) and up to 500 trials.
- No transaction costs.
- Only two kinds of edge. The searches can only partly capture the constant drift. The signal-based edge uses exactly the signals the searches have, which real edges may not.
- Step 1.0 is the largest step tested, so larger steps might do better or worse.
- Sign randomization of real data is not yet implemented.

## How to Reproduce
```bash
uv sync
uv run pytest
uv run python -m dsrloop.runner
uv run python -m dsrloop.power
uv run python -m dsrloop.power signal
uv run python -m dsrloop.matched
uv run python -m dsrloop.figures
```

## References
Bailey, D. H., & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality. *Journal of Portfolio Management*, 40(5), 94–107. https://doi.org/10.3905/jpm.2014.40.5.094

Gençay, E. (2026). Can a search hold its own bar? In-loop deflation and its exploits in autonomous strategy discovery. arXiv:2611.14539. https://arxiv.org/abs/2611.14539

Sobti, S. S. (2026). Deflate by Bits, Not Trials: Why Query-Counted Deflated Sharpe Ratios Fail Under Adaptive Search, and a Sealed-Holdout Remedy. SSRN Working Paper 7557458. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7557458
