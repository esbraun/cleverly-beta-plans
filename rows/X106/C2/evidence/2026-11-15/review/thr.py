import numpy as np
from concurrent.futures import ThreadPoolExecutor
rng = np.random.default_rng(0)
c, M, Q = 300, 6000, 3
As = [rng.normal(size=(c, M)) for _ in range(8)]
W = rng.random((M, Q))
alone = [A @ W for A in As]
with ThreadPoolExecutor(4) as ex:
    conc = list(ex.map(lambda A: A @ W, As))
print("dense (c,M)@(M,Q) alone == concurrent from 4 threads:", all(np.array_equal(x, y) for x, y in zip(alone, conc)))
B = rng.normal(size=(200000, 6))
full = B.T @ B
with ThreadPoolExecutor(4) as ex:
    outs = list(ex.map(lambda _: B.T @ B, range(4)))
print("(n,P)^T(n,P) alone == concurrent:", all(np.array_equal(full, o) for o in outs))
