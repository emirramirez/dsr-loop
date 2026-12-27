import numpy as np
from dsrloop.market import hidden_weights, planted_edge, pure_noise, signal_edge
from dsrloop.signals import build_signals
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

def test_signal_edge_pays_the_hidden_position():
    for n in (4, 12, 40):
        r, noise = signal_edge(2.0, n), signal_edge(0.0, n)
        position = np.where(hidden_weights(n) @ build_signals(r, n) > 0, 1.0, -1.0)
        c = 2.0 / np.sqrt(252) * 0.01
        np.testing.assert_allclose(r[BURN:] - noise[BURN:], c * position, atol=1e-12)
        np.testing.assert_array_equal(r[:BURN], noise[:BURN])
