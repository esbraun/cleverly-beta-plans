import sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.survival._targeting import tilt_jumps
rng = np.random.default_rng(0)
J, c, M = 3, 200, 300
d = rng.random((1, J, c, M)) * 0.3 / J
x = [rng.normal(size=(1, J, c, M)) * s for s in (0.5, 1.0, 0.2)]
seq = d
for xi in x:
    seq = tilt_jumps(seq, xi)
once = tilt_jumps(d, sum(x))
print("max rel diff, three tilts vs one tilt by the summed increment:", np.max(np.abs(seq - once) / once))
