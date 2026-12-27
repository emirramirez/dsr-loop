import numpy as np
from dsrloop.config import BURN, T
from dsrloop.holdout import SEARCH_DAYS, holdout_psr, run_searches
from dsrloop.market import pure_noise
from dsrloop.signals import build_signals

def test_searches_never_see_the_holdout():
    r = pure_noise(0)
    changed = r.copy()
    changed[BURN + SEARCH_DAYS:] = np.random.default_rng(0).normal(0.01, 0.05, T - SEARCH_DAYS)
    before = run_searches(build_signals(r, 4), r[-T:], 0)
    after = run_searches(build_signals(changed, 4), changed[-T:], 0)
    for key in before:
        np.testing.assert_array_equal(before[key].sharpes, after[key].sharpes)
        np.testing.assert_array_equal(before[key].weights, after[key].weights)

def test_holdout_uses_only_the_holdout():
    r = pure_noise(0)
    signals, r_test, w = build_signals(r, 4), r[-T:].copy(), np.array([1.0, 0.0, 0.0, 0.0])
    before = holdout_psr(signals, r_test, w)
    r_test[:SEARCH_DAYS] = 0.05
    assert holdout_psr(signals, r_test, w) == before
    r_test[SEARCH_DAYS:] += 0.01 * np.sign(signals[0, SEARCH_DAYS:])
    assert holdout_psr(signals, r_test, w) > 0.99
