"""Coverage near a tie of two policies, on the review's abstract design (evidence-review/spread.py): one N(0,1) mean per
arm and cluster, five balanced folds, the arm with the larger training mean, effect d/sqrt(J). python ties.py"""
import numpy as np
from scipy.stats import t
V = 5
def cell(J, h, reps=4000, block=100):
    rng = np.random.default_rng([369, J, int(h * 100)]); m = J // V; f = np.arange(J) // m; delta = h / np.sqrt(J); rows = []
    for _ in range(reps // block):
        x = rng.normal(size=(block, J, 2)); x[:, :, 1] += delta
        s = x.reshape(block, V, m, 2).sum(2); tot = s.sum(1, keepdims=True); a = (tot - s).argmax(2)
        pick = lambda z, k: np.take_along_axis(z, k[..., None], 2)[..., 0]
        err = pick(s / m, a).mean(1) - delta * a.mean(1)
        within = x.reshape(block, V, m, 2).var(axis=2, ddof=0); ic = np.sqrt(pick(within, a).sum(1) / m * J / (J - 1)) / V  # the default's cluster multiplier
        again, held = [], []
        for g in range(J):
            u = s.copy(); u[:, f[g]] -= x[:, g]; n = np.full(V, m); n[f[g]] -= 1
            k = (u.sum(1, keepdims=True) - u).argmax(2)
            for out, c in ((again, k), (held, a)): out.append((pick(u, c) / n).mean(1))
        rows.append(np.column_stack([err, ic, *[np.std(o, axis=0) * np.sqrt(J - 1) for o in (again, held)]]))
    r = np.concatenate(rows); q = t.ppf(.975, J - 2) if J < 40 else 1.96; sd = r[:, 0].std()
    print(f"{J:4} {h:4} | {sd:.4f} |", " | ".join(f"{r[:, i].mean() / sd:.2f} {(abs(r[:, 0]) < q * r[:, i]).mean():.3f}" for i in (1, 2, 3)), flush=True)
print("clusters, effect*sqrt(J) | SD | then SE/SD and coverage of: influence curve | main | held")
for J in (20, 100, 300):
    for h in (0, 1, 2, 3, 4, 6): cell(J, h, 4000 if J < 300 else 2000)
