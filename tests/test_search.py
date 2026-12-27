import numpy as np
from dsrloop.config import rng_for
from dsrloop.search import independent_search, loop_search
from dsrloop.market import pure_noise

def test_independent_search_length():
    r = pure_noise()
    log = independent_search(r, n_signals=4, n_trials=100)
    assert len(log.sharpes) == 100
    assert len(log.weights) == 100

def test_loop_search_refines_only_the_winner():
    """Every candidate must be one step from the best trial so far, never from a loser."""
    n_signals, n_trials, step = 4, 50, 0.3
    log = loop_search(pure_noise(), n_signals, n_trials, step)

    rng = rng_for(11, 0)  # replay loop_search's own random draws
    rng.normal(size=n_signals)  # first trial
    best = 0
    for i in range(1, n_trials):
        expected = log.weights[best] + step / np.sqrt(n_signals) * rng.normal(size=n_signals)
        np.testing.assert_allclose(log.weights[i], expected / np.linalg.norm(expected))
        improved = log.sharpes[i] > log.sharpes[best]
        assert log.accepted[i] == improved
        if improved:
            best = i

    assert not all(log.accepted)  # the run must include losers for this test to mean anything

def test_loop_search_accepted_flags():
    r = pure_noise()
    log = loop_search(r, n_signals=4, n_trials=20, step=0.3)
    assert len(log.accepted) == 20
    assert all(isinstance(x, bool) for x in log.accepted)
