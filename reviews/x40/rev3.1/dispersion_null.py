"""X40 rev 3.1 (m-a): rule (D), the aggregate dispersion of the counts, on null and atom laws.

(D): over the k distinct at-risk doses with counts c(v) and lambda(v) the mean count of the 10
distinct values on each side (only the neighbours that exist, at the support edges),
X2 = sum (c - lambda)^2 / lambda, z = (X2 - k) / sqrt(2 k); refuse when z > 6.  Applied only when the
record has ties (k < number of rows); a record with no ties has no atom.
Also (C') = rev 3's rule (C) restricted to a coarse record (at most 100 distinct at-risk values).
Prints each rule's refusal rate per law and n, and the rev 3.1 union (A) or (C') or (D).
"""
import functools, sys
import numpy as np
from scipy.stats import truncnorm
sys.path.insert(0, ".")
import atom_rules as ac
print = functools.partial(print, flush=True)
COARSE_K = 100

def lam_of(c, W=10):
    k = len(c)
    pad = np.concatenate([np.zeros(W), c.astype(float), np.zeros(W)])
    have = np.concatenate([np.zeros(W), np.ones(k), np.zeros(W)])
    cs, hs = np.cumsum(np.r_[0, pad]), np.cumsum(np.r_[0, have])
    i = np.arange(k) + W
    return (cs[i + W + 1] - cs[i - W] - c) / np.maximum(hs[i + W + 1] - hs[i - W] - 1, 1)

def rule_d(a):
    v, c = np.unique(a, return_counts=True)
    k = len(c)
    if k == len(a):
        return False
    lam = np.maximum(lam_of(c), 1e-12)
    return (np.sum((c - lam) ** 2 / lam) - k) / np.sqrt(2 * k) > 6

def rounded(step, gen):
    return lambda n, r: np.round(gen(n, r) / step) * step
cont = ac.cont
lognorm = lambda n, r: np.exp(r.normal(1.5, 0.5, n))            # skewed, steep near the mode
bimodal = lambda n, r: np.where(r.random(n) < 0.5, r.normal(4, 0.4, n), r.normal(7, 0.4, n))
def list_law(M, rnd):
    def law(n, r):
        a = cont(n, r)
        on = r.random(n) < 0.40
        a[on] = np.linspace(3.0, 9.0, M)[r.integers(0, M, on.sum())]
        return np.round(a, 2) if rnd else a
    return law
null = {
    "null: unrounded truncated normal": cont,
    "null: truncated normal rounded to 0.01": rounded(0.01, cont),
    "null: truncated normal on a 0.015 grid": rounded(0.015, cont),
    "null: lognormal rounded to 0.01": rounded(0.01, lognorm),
    "null: narrow bimodal rounded to 0.01": rounded(0.01, bimodal),
    "null: narrow bimodal rounded to 0.001": rounded(0.001, bimodal),
}
alt = {
    "coarse grid: rounded to 0.1, no atom": rounded(0.1, cont),
    "200 list points, 0.2% each, unrounded": list_law(200, False),
    "200 list points, 0.2% each, cent-rounded": list_law(200, True),
    "50 list points, 0.8% each, cent-rounded": list_law(50, True),
}
def main():
    rng = np.random.default_rng(40_07)
    for group, laws in (("null", null), ("atoms", alt)):
        for name, law in laws.items():
            for n, reps in ((1_000, 300), (2_000, 300), (100_000, 30)):
                out = []
                for _ in range(reps):
                    a = law(n, rng)
                    fa, fc = ac.flags(a)
                    coarse = len(np.unique(a)) <= COARSE_K
                    out.append((fa > 0, fc > 0, fc > 0 and coarse, rule_d(a)))
                o = np.array(out)
                print(f"{name:42s} n={n:>7,}: (A) {o[:,0].mean():.3f}  rev3 (C) {o[:,1].mean():.3f}  (C) at k<={COARSE_K} {o[:,2].mean():.3f}  (D) {o[:,3].mean():.3f}  "
                      f"rev 3.1 (A|C'|D) {(o[:,0]|o[:,2]|o[:,3]).mean():.3f} of {reps}")


if __name__ == "__main__":
    main()
