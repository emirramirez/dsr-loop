import pandas as pd
import pytest
from dsrloop.power import power_rates
from dsrloop.runner import run_cell

def test_power_rates_keeps_sharpes_and_cells_apart():
    # Passes out of 4 reps for loop_std in each (planted Sharpe, n_trials) cell
    passes = {(1.0, 100): 0, (1.0, 500): 1, (2.0, 100): 2, (2.0, 500): 4}
    df = pd.DataFrame([
        {"planted_sharpe": s, "n_signals": 4, "n_trials": n, "step": 0.3,
         "ind_std": 0.5, "ind_noise": 0.5, "loop_std": 0.99 if i < k else 0.5, "loop_noise": 0.5}
        for (s, n), k in passes.items() for i in range(4)
    ])

    out = power_rates(df)

    assert len(out) == 4 * 4
    loop = out[out["verdict"] == "loop_std"].set_index(["planted_sharpe", "n_trials"])["power"]
    assert loop.to_dict() == pytest.approx({cell: k / 4 for cell, k in passes.items()})

def test_run_cell_uses_planted_edge():
    noise = run_cell(0, 4, 20, 0.3, 1e-3)
    planted = run_cell(0, 4, 20, 0.3, 1e-3, planted_sharpe=3.0)
    assert planted["ind_best"] != noise["ind_best"]
