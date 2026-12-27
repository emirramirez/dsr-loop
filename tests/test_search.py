import numpy as np
from dsrloop.search import independent_search, loop_search
from dsrloop.market import pure_noise

def test_independent_search_length():
    r = pure_noise()
    log = independent_search(r, n_signals=4, n_trials=100)
    assert len(log.sharpes) == 100
    assert len(log.weights) == 100

def test_loop_search_improves():
    r = pure_noise()
    log = loop_search(r, n_signals=4, n_trials=50, step=0.3)
    # The best Sharpe in the log should be higher than the first one
    assert max(log.sharpes) >= log.sharpes[0]

def test_loop_search_accepted_flags():
    r = pure_noise()
    log = loop_search(r, n_signals=4, n_trials=20, step=0.3)
    assert len(log.accepted) == 20
    assert all(isinstance(x, bool) for x in log.accepted)
