"""Diagnostic only. One visit, two plans, five known partitions."""
import warnings
from collections import Counter

from repro import np, t, _row_support

rng = np.random.default_rng(0xBCAD417907213)
counts = Counter()
for i in range(40):
    z = t["panel"]()
    z["V"] = rng.uniform(-1, 1, len(z))
    if i % 4 >= 2:
        z["Y"] = rng.uniform(0, 10, len(z))
    if i % 2:
        z.loc[z.index >= 80, "W"] = 0
    z = z.iloc[rng.permutation(len(z))].reset_index(drop=True)
    for kind in ("dummy", "interaction", "spline", "close", "dense"):
        def design(label, time, h):
            a = np.full(len(h), float(label == "r"))
            v = h.V.to_numpy()
            b = np.ones(len(h))
            if kind == "dummy":
                return np.c_[b, a, h.W, a*h.W]
            if kind == "interaction":
                return np.c_[b, a, v, a*v]
            if kind == "spline":
                return np.c_[b, a, v, v*v, v**3, np.maximum(v, 0)**3]
            if kind == "close":
                return np.c_[b, a, v, v+.002*v*v]
            return np.c_[b, v+.3*a, np.sin(3*v+a), np.cos(v-2*a)]

        x = np.stack([design(k, 1, z) for k in ("r", "never")], 1)
        n, c, p = x.shape
        names = tuple(f"b{j}" for j in range(p))
        msm = t["MSM"](design=design, terms=names, design_kind="known", link="identity")
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            result = t["fit"](z, msm=msm)
        held = [result.estimates[f"msm_regimen[{j}]"].inference == "constant_node_plugin"
                for j in names]
        counts[kind, "fits"] += 1
        counts[kind, "any held"] += int(any(held))
        a = x.reshape(-1, p)
        pred = np.zeros(len(a), int)
        if kind in ("dummy", "interaction"):
            pred = a[:, 1].astype(int)
            if kind == "dummy":
                pred += 2*a[:, 2].astype(int)
        assert np.linalg.cond(a) < 40000
        # Unit weights and identity link. Check for a clear gap around the cut.
        h = abs(np.linalg.pinv(a))
        ratio = h / h.max(1, keepdims=True)
        assert not np.any((ratio > 1e-10) & (ratio < 1e-8))
        bad = False
        for r, j, s in [(np.arange(len(a)), np.arange(p), 1),
                        (rng.permutation(len(a)), rng.permutation(p),
                         np.resize([1e6, .001, -2.], p))]:
            o = np.ones((len(a), 1))
            g, l, u = _row_support((a[r][:, j]*s)[:, None], o[:, 0], o, o)
            pairs = np.unique(np.c_[g[:, 0], pred[r]], axis=0)
            bad |= (u.any() or len(pairs) != len(np.unique(pred))
                    or len(pairs) != len(np.unique(g))
                    or not np.array_equal(l[:, 0], (ratio.T > 1e-9)[r][:, j]))
        counts[kind, "disputed"] += int(bad)
    if i % 10 == 9:
        print(i+1, counts, flush=True)
