"""M2: does any registered draw of an `msm=` study fail R2 (a rare level in one arm only)? Reads the pinned seeds.
Run from the cleverly-tmle checkout: python m2_sweep.py"""
import sys, os
sys.path.insert(0, os.getcwd())
os.environ["OMP_NUM_THREADS"] = "1"
from multiprocessing import Pool
import numpy as np
from tests.studies import projection_thin_cells as P, replicate_thin_projections as R
S = {"P": P, "R": R}
CHUNK = 500
def one(arg):
    s, name, lo, hi = arg; st = S[s]; law = st.CELLS[name].law; smallest = 10**9; bad = []
    for i in range(lo, hi):
        f = st.laws.draw(law, st.sample_rng(name, i, 0)); v = f["V"].to_numpy() == 1; a = f["A"].to_numpy()
        c = min(int((v & (a == k)).sum()) for k in (0, 1)); smallest = min(smallest, c)
        if c <= 1: bad.append((i, c))
    return s, name, smallest, bad
if __name__ == "__main__":
    jobs = [(s, n, i, min(i + CHUNK, c.kept)) for s, st in S.items() for n, c in st.CELLS.items()
            if c.law.family in ("msm", "logit_msm") and not n.startswith("dense") for i in range(0, c.kept, CHUNK)]
    out = {}
    with Pool(3) as pool:
        for s, n, m, b in pool.imap_unordered(one, jobs):
            o = out.setdefault((s, n), [10**9, []]); o[0] = min(o[0], m); o[1] += b
    for k, v in sorted(out.items()): print(k, S[k[0]].CELLS[k[1]].kept, "fewest rare rows in an arm", v[0], "draws with 0 or 1:", v[1])
