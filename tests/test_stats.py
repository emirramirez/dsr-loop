import numpy as np
from dsrloop.stats import dsr, expected_max_sharpe

def test_dsr_reference_100():
    # Recalled from Bailey & López de Prado example
    # Annual SR = 2.5, 250 days/year, T=1250, annualized trial var=0.5
    # skew=-3, kurt=10, n=100
    sr_annual = 2.5
    sr_daily = sr_annual / np.sqrt(250)
    var_daily = 0.5 / 250
    T = 1250
    skew = -3.0
    kurt = 10.0
    n = 100

    result = dsr(sr_daily, n, var_daily, T, skew, kurt)
    assert abs(result - 0.9004) < 1e-4

def test_dsr_reference_46():
    sr_annual = 2.5
    sr_daily = sr_annual / np.sqrt(250)
    var_daily = 0.5 / 250
    T = 1250
    skew = -3.0
    kurt = 10.0
    n = 46

    result = dsr(sr_daily, n, var_daily, T, skew, kurt)
    assert abs(result - 0.9505) < 1e-4
