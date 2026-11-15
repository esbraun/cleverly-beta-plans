"""Per-block Mammen fill kernels at 40 x 100k (the 100k band block). Run at b2cc2573."""
import json, time, numpy as np
from cleverly.inference.multiplier import _MAMMEN_HIGH as H, _MAMMEN_LOW as L, _MAMMEN_THRESHOLD as T
s = (40, 100_000); out = np.empty(s); out2 = np.empty(s); D = L - H
assert H + D == L
def timed(fn, reps=20):
    fn(); t = time.perf_counter()
    for _ in range(reps): fn()
    return (time.perf_counter() - t) / reps * 1e3
r1 = np.random.default_rng(1); r2 = np.random.default_rng(1)
rec = {
  "integers_ms": timed(lambda: r1.integers(0, 2**32, size=s, dtype=np.uint32)),
  "random_raw_ms": timed(lambda: r2.bit_generator.random_raw(s[0]*s[1]//2).view(np.uint32)),
}
flags = np.random.default_rng(2).integers(0, 2**32, size=s, dtype=np.uint32) < T
def masked(): np.copyto(out, H); np.copyto(out, L, where=flags)
def affine(): np.multiply(flags, D, out=out2); np.add(out2, H, out=out2)
rec["masked_copyto_ms"] = timed(masked); rec["multiply_add_ms"] = timed(affine)
masked(); affine(); rec["bitwise"] = out.tobytes() == out2.tobytes()
print(json.dumps(rec))
