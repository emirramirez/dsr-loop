import numpy as np
from dsrloop.verdicts import standard_dsr, noise_dsr
from dsrloop.search import independent_search
from dsrloop.market import pure_noise

def test_verdicts_return_float():
    r = pure_noise()
    log = independent_search(r, n_signals=4, n_trials=50)
    v1 = standard_dsr(log, r, n_signals=4)
    v2 = noise_dsr(log, r, n_signals=4, noise_var=0.0001)
    assert isinstance(v1, float)
    assert isinstance(v2, float)
    assert 0.0 <= v1 <= 1.0
    assert 0.0 <= v2 <= 1.0
