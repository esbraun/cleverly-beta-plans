"""The samples of routes2.py: `d` fails under the rule A = W, `ds` under A = 1, `late` has a covariate after visit 1."""
from common import *
d = law(4)
def static(seed=4, h=((.5, .1), (1., .2)), share=.5, n=600):
    g = np.random.default_rng(seed); w = np.repeat([0, 1], n // 2); a = g.integers(0, 2, n); alive = np.ones(n, bool); cum = ~alive; kind = np.where(g.random(n) < share, "P", "Q"); x = {"W": w, "A": a}
    for k, (hi, lo) in enumerate(h, 1):
        e = alive & (g.random(n) < np.where(a == 1, hi, lo)); alive = alive & ~e; cum = cum | e
        for c in "PQ": x[f"{c}{k}"] = (cum & (kind == c)).astype(int)
        x[f"E{k}"] = cum.astype(int)
    return pd.DataFrame(x)
ds = static()
late = d.assign(L=np.random.default_rng(1).normal(size=len(d))); late["L"] = late.L.where(late.E1 == 0)
everyone = static(5, ((.5, .1), (1., 1.)))
