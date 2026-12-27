import pandas as pd
import pytest
from dsrloop.runner import false_pass_rates

def test_false_pass_rates():
    # One cell of 10 reps. A DSR of exactly 0.95 is not a pass.
    df = pd.DataFrame({
        "n_signals": 4,
        "n_trials": 100,
        "step": 0.3,
        "ind_std": [0.5] * 10,
        "loop_std": [0.96, 0.99, 0.95] + [0.5] * 7,
        "loop_noise": [0.95] * 10,
    })

    out = false_pass_rates(df).set_index("verdict")

    assert len(out) == 3
    assert (out["reps"] == 10).all()
    # Wilson bounds computed from the closed-form formula, not scipy
    expected = {
        "ind_std": (0, 0.0, 0.0, 0.2775),
        "loop_std": (2, 0.2, 0.0567, 0.5098),
        "loop_noise": (0, 0.0, 0.0, 0.2775),
    }
    for verdict, values in expected.items():
        actual = out.loc[verdict, ["passes", "false_pass_rate", "ci_low", "ci_high"]]
        assert tuple(actual) == pytest.approx(values, abs=1e-4)
