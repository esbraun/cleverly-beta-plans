import sys, pickle, time, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from cleverly.survival import _longitudinal_targeting as TG
rec = pickle.load(open(sys.argv[1], "rb"))
r = max([r for r in rec if r["kw"].get("walk", True)], key=lambda r: r["problem"].size)
p, s = r["problem"], r["initial"]
E, c, M = s.exits.shape
J, _, U, B = s.continuation.shape
v = np.ones(p.n_targets) / 2
for name, f in (("evaluate", lambda: TG._evaluate(p, s, 1)), ("direction", lambda: TG._direction(p, s, v, 1)),
                ("tilt", lambda: TG.tilt(s, s.exits, s.continuation, 1e-3))):
    f(); t0 = time.perf_counter(); k = 3
    for _ in range(k): f()
    dt = (time.perf_counter() - t0) / k
    print(f"{name:9s} c={c} M={M} U={U}: {dt:.3f} s  = {dt/(c*M)*1e9:.1f} ns per (row, time) cell")
