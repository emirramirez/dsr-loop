import numpy as np
from dsrloop.market import pure_noise, planted_edge
from dsrloop.config import T, BURN

def test_pure_noise_mean_near_zero():
    r = pure_noise()
    test_window = r[BURN:]
    assert abs(test_window.mean()) < 0.001

def test_planted_edge_sharpe():
    for annual in (1.0, 2.0, 3.0):
        r = planted_edge(annual)
        test_window = r[BURN:]
        sr_daily = test_window.mean() / test_window.std(ddof=1)
        sr_annual = sr_daily * np.sqrt(252)
        # Allow some sampling error
        assert abs(sr_annual - annual) < 0.5

def test_shapes():
    assert pure_noise().shape == (T + BURN,)
    assert planted_edge(1.0).shape == (T + BURN,)
