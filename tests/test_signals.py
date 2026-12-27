import numpy as np
from dsrloop.signals import build_signals, strategy_returns
from dsrloop.config import T, BURN

def test_no_lookahead():
    """Changing future returns must not change past signals."""
    rng = np.random.default_rng(0)
    r = rng.normal(0, 0.01, T + BURN)

    for n in (4, 12, 40):
        signals_before = build_signals(r, n)

        # Corrupt returns from day 500 onward in the test window
        r_corrupt = r.copy()
        r_corrupt[BURN + 500:] = rng.normal(0, 0.05, len(r) - (BURN + 500))

        signals_after = build_signals(r_corrupt, n)

        # Signals through day 500 must be identical: day 500's signal may only use
        # returns through day 499, so this also catches use of the same day's return
        np.testing.assert_array_almost_equal(
            signals_before[:, :501],
            signals_after[:, :501],
            decimal=12,
        )

def test_lookahead_alarm():
    """A strategy that uses today's return should produce an extreme Sharpe."""
    rng = np.random.default_rng(1)
    r_full = rng.normal(0, 0.01, T + BURN)
    r_test = r_full[BURN:]

    # Build normal signals
    signals = build_signals(r_full, 4)

    # Cheat hard: set the only signal to today's return
    signals_cheat = np.zeros_like(signals)
    signals_cheat[0] = r_test

    # Put all weight on the cheating signal
    w = np.zeros(4)
    w[0] = 1.0

    rets = strategy_returns(signals_cheat, r_test, w)
    sr = rets.mean() / rets.std(ddof=1)

    # Should be absurdly high
    assert sr > 1.0

def test_shapes():
    rng = np.random.default_rng(2)
    r = rng.normal(0, 0.01, T + BURN)

    for n in (4, 12, 40):
        signals = build_signals(r, n)
        assert signals.shape == (n, T)

        w = np.ones(n) / n
        rets = strategy_returns(signals, r[BURN:], w)
        assert rets.shape == (T,)
