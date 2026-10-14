"""X40 rev 3 (N1): the undeclared-atom check R-b4 on the laws its witnesses use.

Rule (A), local excess: sort the distinct at-risk doses; for each value v with count c(v) >= 5,
lambda(v) is the mean count of the 10 distinct values on each side (v excluded); v is flagged when
P(Poisson(lambda) >= c(v)) < 1e-6 / (number of distinct values).
Rule (C), coarse record: a value with more than 1% of the rows and at least 20 rows.
Prints the share of replicates with a refusal, per law and n.
"""
import functools
import numpy as np
from scipy.stats import poisson, truncnorm
print = functools.partial(print, flush=True)
ALPHA, WINDOW, FLOOR = 1e-6, 10, 5

def flags(a):
    v, c = np.unique(a, return_counts=True)
    k = len(v)
    pad = np.concatenate([np.zeros(WINDOW), c.astype(float), np.zeros(WINDOW)])
    have = np.concatenate([np.zeros(WINDOW), np.ones(k), np.zeros(WINDOW)])
    cs, hs = np.cumsum(np.r_[0, pad]), np.cumsum(np.r_[0, have])
    idx = np.arange(k) + WINDOW
    tot = cs[idx + WINDOW + 1] - cs[idx - WINDOW] - c
    num = hs[idx + WINDOW + 1] - hs[idx - WINDOW] - 1
    lam = tot / np.maximum(num, 1)
    rule_a = (c >= FLOOR) & (poisson.sf(c - 1, np.maximum(lam, 1e-12)) < ALPHA / k)
    rule_c = (c > 0.01 * len(a)) & (c >= 20)
    return rule_a.sum(), rule_c.sum()

def cont(n, r):
    return truncnorm.rvs(-2, 2, loc=6, scale=1.5, size=n, random_state=r)

def list_law(n, r):
    a = cont(n, r)
    on = r.random(n) < 0.40
    a[on] = np.linspace(3.0, 9.0, 50)[r.integers(0, 50, on.sum())]
    return a

def one_atom(n, r, share):
    a = cont(n, r)
    a[r.random(n) < share] = 6.37
    return a

laws = {
    "50 list points, 0.8% each (40% on atoms)": list_law,
    "rounded to 0.01, no atom": lambda n, r: np.round(cont(n, r), 2),
    "one atom of 0.5%": lambda n, r: one_atom(n, r, 0.005),
    "rounded to 0.01 plus one atom of 0.5%": lambda n, r: np.round(one_atom(n, r, 0.005), 2),
    "rounded to 0.1, no atom": lambda n, r: np.round(cont(n, r), 1),
}
rng = np.random.default_rng(40_06)
for name, law in laws.items():
    for n, reps in ((2_000, 200), (100_000, 20)):
        res = np.array([flags(law(n, rng)) for _ in range(reps)])
        print(f"{name:42s} n={n:>7,}: refused by (A) in {np.mean(res[:, 0] > 0):.3f}, by (C) in {np.mean(res[:, 1] > 0):.3f}, by either in {np.mean((res > 0).any(axis=1)):.3f} of {reps} draws")
