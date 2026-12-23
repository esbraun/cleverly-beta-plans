"""ATT df candidates: the plug-in part on the rows the ATT averages over, and a bound."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, read as r
from scipy.special import stdtrit
for pat in ("/tmp/x313f/fresh-site-*", "/tmp/x313f/fresh-site24-*", "/tmp/x313f/fresh-within14*", "/tmp/x313/sparse-ct*", "/tmp/x313/few-*share-9*", "/tmp/x313/few-*share-20*", "/tmp/x313/few-unequal_arms-6*"):
    g, _ = r.load(pat)
    for (key, name), rows in g.items():
        if name != "att": continue
        E = np.array([x["err"] for x in rows]); sd = E.std(); out = {}
        for x in rows:
            o, i = r.rules(x); var, df = o["U+dall"]; n = x["n"]; scale = n / x["wmass"].sum(); arms = x["arms"]
            s = next(l for g_, l, _, _ in arms if g_ > 0); J = len(s); read = (s > 0) | (np.abs(x["curve"]) > 0); Jr = read.sum(); k = (Jr - 1) / Jr / np.maximum(1 - s, 1e-9) ** 2
            Rs = [scale * g_ * R for g_, _, _, R in arms]; v = [(R ** 2).sum() for R in Rs]; Q = x["curve"] - sum(Rs); vq = (k * (Q - s * Q.sum()) ** 2).sum()
            hc = [max((q * (1 - 2 * l) + l * l).sum(), .5) for _, l, q, _ in arms]
            pa = [a / h * q for a, h, (_, _, q, _) in zip(v, hc, arms)]; t = s ** 2 / (s ** 2).sum()
            own = min(i["D"], r.bm(sum(pa) + vq * t)); row = min(i["D"], r.bm(sum(pa) + vq * s / s.sum()))
            bound = min([i["D"]] + [r.bm(p) for p in pa])
            for nm, d in (("U+dall", df), ("treated mass^2", own), ("treated mass", row), ("min block", bound), ("shipped", None)):
                va, d_ = (o["shipped"] if d is None else (var, d)); out.setdefault(nm, []).append((va, d_))
        print(key, len(E), " | ".join(f"{nm} {np.mean(np.abs(E) <= np.sqrt([a for a, _ in z]) * stdtrit([max(b, 1) for _, b in z], .975)):.3f} (df {np.median([b for _, b in z]):.1f})" for nm, z in out.items()))
