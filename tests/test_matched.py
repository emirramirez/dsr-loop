import numpy as np
import pytest
from dsrloop.matched import matched_power

def test_matched_power_gives_every_verdict_the_same_false_pass_rate():
    rng = np.random.default_rng(0)
    # The second verdict's DSRs are inflated on noise and on the edge alike, so its power must not look better
    null = rng.permutation(np.arange(100) / 200)
    planted = np.repeat([0.1, 0.48], [70, 30])
    null, planted = np.stack([null, null + 0.5], axis=1), np.stack([planted, planted + 0.5], axis=1)

    cutoff, power = matched_power(null, planted, 0.05)

    assert (null > cutoff).mean(axis=0) == pytest.approx([0.05, 0.05])
    assert power == pytest.approx([0.3, 0.3])
