"""The closed form of pilot.py against the library, and fit times. Both survival models."""
from common import *; import time, pilot
g = np.random.default_rng(3)
for i in range(3):
    while True:
        w, a, f, t, I = pilot.cell(g, 300, .4, .01, .5)
        if not (t[f] == 3).any(): break
    d = pd.DataFrame(dict(W=w, A=a, P1=I[:, 0], P2=I[:, 1], Q1=I[:, 2], Q2=I[:, 3])).astype(int)
    L, C = pilot.curves(w, f, I)
    for m in ("hazard", "iterated_mean"):
        s = time.time(); r = fit(d, m); s = time.time() - s
        e = [r.estimates[f"cif_regimen[rule, {c} @ t={k}]"] for c in "PQ" for k in (1, 2)]
        print(m, f"{s:.2f}s", "psi gap", max(abs(x.psi - y) for x, y in zip(e, L)), "se ratio", [round(x.plugin_std_error / np.sqrt((C[:, j] ** 2).mean() / 300), 5) for j, x in enumerate(e)])
