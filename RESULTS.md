# Detailed Results

The short version is in [README.md](README.md). This file has the full tables, figures and discussion.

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

## Why the Loop Breaks the DSR

![DSR bar and winner's Sharpe during a search](results/figures/mechanism.png)

The standard DSR sets its bar from the spread of the trial Sharpes. In the loop, new trials cluster around the current winner, so that spread stays small and the bar stays low while the winner keeps climbing. On pure noise with 40 signals and step 0.3, the loop's winner averages an annual Sharpe of 1.92 after 500 trials, against a standard bar of 1.18 and a noise bar of 1.36. Under independent search the winner (1.33) stays just below both bars (1.36).

The bar does not fall on average. Between trials 100 and 500 it rises more slowly than the winner in every case checked but one: step 1.0 with 4 signals, where the loop almost never passes on noise. In that 300-rep check, at steps 0.1 and 0.3, the bar was lower at trial 500 than at trial 100 in 15-27% of individual runs. The averages for all signal counts at step 0.3 are in `results/summary/mechanism.csv`.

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

## One-Look Holdout

Here the search sees only the first 750 of the 1,250 test days. The winner is then tested once on the last 500, and passes if the probability that its true Sharpe is above zero is over 0.95. There is no correction for the number of trials. The grid is the same, with 1000 reps per cell. All pass rates and their 95% Wilson intervals are in `results/summary/holdout.csv`.

False passes on pure noise:

| Signals | Trials | Independent | Loop, step 0.1 | Loop, step 0.3 | Loop, step 1.0 |
|---------|--------|-------------|----------------|----------------|----------------|
| 4 | 100 | 5.6% | 4.6% | 4.5% | 5.2% |
| 4 | 500 | 4.9% | 4.3% | 4.7% | 5.5% |
| 12 | 100 | 4.1% | 4.6% | 5.9% | 5.1% |
| 12 | 500 | 4.7% | 3.7% | 6.3% | 4.6% |
| 40 | 100 | 5.0% | 4.8% | 4.0% | 3.8% |
| 40 | 500 | 6.1% | 3.8% | 3.7% | 4.0% |

Power with 500 trials and the loop at step 1.0. Each cell shows the holdout first, then the noise DSR on all 1,250 days with its cutoff set for 5% false passes:

| Edge | Signals | Independent, Sharpe 2 | Loop, Sharpe 2 | Independent, Sharpe 3 | Loop, Sharpe 3 |
|------|---------|-----------------------|----------------|-----------------------|----------------|
| Constant drift | 4 | 12.9 / 21.2% | 12.3 / 19.2% | 40.2 / 71.4% | 39.5 / 69.0% |
| Constant drift | 12 | 45.6 / 77.9% | 43.8 / 73.6% | 91.7 / 99.8% | 90.4 / 99.7% |
| Constant drift | 40 | 31.1 / 62.0% | 31.5 / 56.1% | 79.8 / 99.0% | 80.5 / 98.2% |
| Signal-based | 4 | 58.6 / 89.2% | 58.4 / 89.5% | 92.1 / 99.9% | 94.0 / 99.8% |
| Signal-based | 12 | 32.2 / 65.8% | 37.9 / 71.5% | 66.7 / 96.5% | 73.9 / 98.3% |
| Signal-based | 40 | 13.2 / 20.5% | 11.5 / 27.5% | 23.7 / 50.1% | 31.7 / 65.2% |

- **The holdout is well calibrated for every search.** False passes are 3.7-6.3%, and the interval contains 5% in all 24 cells. This is expected here, because the simulated noise in the holdout is independent of everything the search saw.
- **It costs power.** At Sharpe 2 and 3 the holdout finds the edge less often than the matched noise DSR in all 96 cells, by 3 to 35 points. The search has fewer days to learn from, and the test has only 500.
- **It is simpler to use.** The matched cutoff has to be found by replaying the whole search on noise. The holdout needs no replay, as long as it is used only once.
- **It can still beat an uncalibrated cutoff.** With independent search at Sharpe 2, the holdout finds 5 to 19 points more edges than the noise DSR at the usual 0.95 cutoff, partly because that cutoff allows at most 0.2% false passes instead of 5%.
- **The comparison between searches holds up.** On the signal-based edge at Sharpe 2 and 3, the loop at step 1.0 is reliably better than independent search in 8 of 12 cells and worse in none. On the constant drift it is reliably better in 1 of 12, which could be chance. Step 0.1 is reliably worse in all 24.

## Related Work
- **Variance dilution.** Gençay (2026) puts the deflated bar inside an LLM strategy search and shows that mediocre near-duplicate trials can lower it, because the measured variance falls faster than the trial count raises the bar. One proposed defence is a fixed floor on the variance. The noise DSR here is a similar idea: it swaps the measured variance for a fixed pure-noise value. The setting differs, since this project applies the DSR once, after the search ends.
- **Formula-based variance.** Dehkordi et al. (2026) test news-trading strategies built on language models. They set the DSR variance with a formula from Lo (2002), (1 + SR²/2) / (T - 1), because most of their logged trials are not Sharpe ratios. Like the noise DSR here, this does not depend on how closely the trials cluster. At zero Sharpe the formula gives an annual spread of 0.45 for this project's 1,250 days, close to the simulated 0.43-0.47. They do not study a refine-the-winner loop, and this project does not run their formula.
- **Deflate by bits.** Sobti (2026) argues that counting trials is the wrong correction for adaptive search. What matters is how much information the validation data reveals to the searcher, and the proposed remedy is a sealed holdout that returns only pass or fail. That fits the 40-signal result here at steps 0.3 and 1.0, where fixing the variance but still counting trials was not enough. The same correction did hold at 40 signals under independent search, which points to the adaptive search as the cause. The one-look holdout above is a simple version of that remedy, with a single pass-or-fail look after the search ends.

## Limitations
- Only one strategy family (linear combination of lagged returns and momentum).
- Only one simple loop (additive Gaussian noise around the current best), at three step sizes (0.1, 0.3 and 1.0) and up to 500 trials.
- No transaction costs.
- Only two kinds of edge. The searches can only partly capture the constant drift. The signal-based edge uses exactly the signals the searches have, which real edges may not.
- Step 1.0 is the largest step tested, so larger steps might do better or worse.
- Only one holdout split (750 days to search, 500 to test), and only one look at it.
- Sign randomization of real data is not yet implemented.

## References
Bailey, D. H., & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting, and Non-Normality. *Journal of Portfolio Management*, 40(5), 94–107. https://doi.org/10.3905/jpm.2014.40.5.094

Dehkordi, A., Kargarzadeh, A., Khaledian, N., Parvini, N., Ghatak, S., & Khaledian, A. (2026). Thinking Fast, Trading Late: System One Decision Models vs the Market. arXiv:2611.03985. https://arxiv.org/abs/2611.03985

Gençay, E. (2026). Can a search hold its own bar? In-loop deflation and its exploits in autonomous strategy discovery. arXiv:2611.14539. https://arxiv.org/abs/2611.14539

Lo, A. W. (2002). The Statistics of Sharpe Ratios. *Financial Analysts Journal*, 58(4), 36-52. https://doi.org/10.2469/faj.v58.n4.2453

Sobti, S. S. (2026). Deflate by Bits, Not Trials: Why Query-Counted Deflated Sharpe Ratios Fail Under Adaptive Search, and a Sealed-Holdout Remedy. SSRN Working Paper 7557458. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7557458
