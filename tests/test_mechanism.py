import numpy as np
import pytest
from dsrloop.market import pure_noise
from dsrloop.mechanism import FIRST, bar_path
from dsrloop.search import loop_search
from dsrloop.stats import expected_max_sharpe

def test_bar_path_matches_the_dsr_formula():
    sharpes = loop_search(pure_noise(0), 4, 500, 0.3).sharpes
    winner, bar = bar_path(("loop", 0, 4, 0.3))
    for k in (FIRST, 100, 500):
        assert winner[k - FIRST] == max(sharpes[:k])
        assert bar[k - FIRST] == pytest.approx(expected_max_sharpe(np.var(sharpes[:k], ddof=1), k))
