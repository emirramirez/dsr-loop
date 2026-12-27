import numpy as np
from scipy.stats import norm

def sharpe(x: np.ndarray) -> float:
    """Per-day Sharpe ratio."""
    x = np.asarray(x)
    return x.mean() / x.std(ddof=1)

def skew_kurt(x: np.ndarray) -> tuple[float, float]:
    """Return (skew, raw kurtosis). Normal kurtosis = 3."""
    x = np.asarray(x)
    m = x.mean()
    d = x - m
    m2 = (d**2).mean()
    m3 = (d**3).mean()
    m4 = (d**4).mean()
    skew = m3 / m2**1.5
    kurt = m4 / m2**2
    return skew, kurt

def expected_max_sharpe(var: float, n: int) -> float:
    """Expected maximum Sharpe under the null (Bailey & López de Prado)."""
    if n <= 1:
        return 0.0
    gamma = 0.5772156649
    z1 = norm.ppf(1 - 1/n)
    z2 = norm.ppf(1 - 1/(n * np.e))
    return np.sqrt(var) * ((1 - gamma) * z1 + gamma * z2)

def psr(sr: float, sr0: float, T: int, skew: float, kurt: float) -> float:
    """Probabilistic Sharpe Ratio."""
    den = np.sqrt(1 - skew * sr + (kurt - 1)/4 * sr**2)
    return norm.cdf((sr - sr0) * np.sqrt(T - 1) / den)

def dsr(sr: float, n_trials: int, var_trials: float, T: int,
        skew: float, kurt: float) -> float:
    """Deflated Sharpe Ratio."""
    sr0 = expected_max_sharpe(var_trials, n_trials)
    return psr(sr, sr0, T, skew, kurt)
