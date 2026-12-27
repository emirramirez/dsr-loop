import numpy as np

MASTER_SEED = 42
T = 1250
BURN = 240

def rng_for(stream: int, *key) -> np.random.Generator:
    return np.random.default_rng(
        np.random.SeedSequence(MASTER_SEED, spawn_key=(stream, *key))
    )
