import numpy as np
from .config import T, BURN, rng_for

def pure_noise(rep: int = 0) -> np.ndarray:
    """Pure noise returns of length T + BURN."""
    rng = rng_for(0, rep)
    return rng.normal(0, 0.01, T + BURN)

def planted_edge(annual_sharpe: float, rep: int = 0) -> np.ndarray:
    """
    Returns with a known annualized Sharpe.
    Mean is set so the realized Sharpe is approximately the target.
    """
    rng = rng_for(1, rep)
    daily_vol = 0.01
    daily_mean = annual_sharpe / np.sqrt(252) * daily_vol
    return rng.normal(daily_mean, daily_vol, T + BURN)

def sign_randomize(returns: np.ndarray, rep: int = 0) -> np.ndarray:
    """Randomly flip the sign of each return (destroys any edge)."""
    rng = rng_for(2, rep)
    signs = rng.choice([-1.0, 1.0], size=len(returns))
    return returns * signs
