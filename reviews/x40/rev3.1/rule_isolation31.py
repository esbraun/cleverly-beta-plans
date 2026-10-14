"""X40 rev 3.1 (m-d): the T-b8 witness laws, one per rule, with every rule's refusal rate.

(A) local excess, (B) density route with ties: fewer distinct values than 320 bins, (C') a value
over 1% and 20 rows on a record of at most 100 distinct values, (D) dispersion z > 6.
"""
import functools, sys
import numpy as np
sys.path.insert(0, ".")
import atom_rules as ac
from dispersion_null import rule_d, rounded, list_law
print = functools.partial(print, flush=True)
cont = ac.cont
def one_atom(n, r, share=0.015):
    a = cont(n, r); a[r.random(n) < share] = 6.37; return a
witness = {
    "(A): one 1.5% atom, unrounded, n=2,000": (one_atom, 2_000),
    "(B): 0.02 grid, no atom, n=1,000": (rounded(0.02, cont), 1_000),
    "(C'): 0.1 grid, no atom, n=1,000 (classifier route: (B) does not apply)": (rounded(0.1, cont), 1_000),
    "(D): 200 list points of 0.2%, cent-rounded, n=2,000": (list_law(200, True), 2_000),
}
rng = np.random.default_rng(40_08)
for name, (law, n) in witness.items():
    out = []
    for _ in range(300):
        a = law(n, rng)
        k = len(np.unique(a))
        fa, fc = ac.flags(a)
        out.append((fa > 0, (k < len(a)) and k < 320, fc > 0 and k <= 100, rule_d(a)))
    o = np.array(out).mean(axis=0)
    print(f"{name:52s}: (A) {o[0]:.3f}  (B) {o[1]:.3f}  (C') {o[2]:.3f}  (D) {o[3]:.3f} of 300")
