"""Finite-n own SD of IPSI robustness cells under the shipped weighted engine (X5 PR2 B1).

Usage: ownsd_engine.py <law> "<cells>" <R> <jobs> <out.jsonl>
Each draw: law.draw(n=2000), law.initial(cell) on the declared learners, weighted TMLE.
Seeds: numpy SeedSequence over ("x5i-ownsd", law, cell, r), outside every declared stream.
"""
import json, sys, time, warnings, zlib
from multiprocessing import Pool
import numpy as np
from tests.studies import _mediation_incremental_law as law
from tests.studies import mediation_incremental as study

def one(task):
    name, cell, r = task
    key = [zlib.crc32(s.encode()) for s in ("x5i-ownsd", name, cell)] + [r]
    ss = np.random.SeedSequence(key)
    sample, fit = (int(x) for x in ss.generate_state(2) % (2**31))
    frame = law.LAWS[name].draw(law.N, sample)
    t = time.process_time()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            base, _, arm = cell.partition("+")
            if arm in ("no_g_tilt", "plug_in"):
                fits = law.initial(law.LAWS[name], frame, base, seed=fit)
                tg = fits.target(mutation="no_g_tilt") if arm == "no_g_tilt" else fits.target(targeted=False)
            else:
                tg = law.initial(law.LAWS[name], frame, cell, seed=fit).target()
            psi = np.asarray(tg.psi)
            est = [*psi, *(psi[i] - psi[k] for i, k in law.contrasts())]
            return dict(law=name, cell=cell, r=r, est=[float(e) for e in est], s=time.process_time() - t)
        except Exception as e:
            return dict(law=name, cell=cell, r=r, error=f"{type(e).__name__}: {e}"[:200])

if __name__ == "__main__":
    name, cells, R, jobs, out = sys.argv[1], sys.argv[2].split(), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    done = set()
    try:
        for line in open(out):
            d = json.loads(line); done.add((d["law"], d["cell"], d["r"]))
    except FileNotFoundError:
        pass
    todo = [(name, c, r) for r in range(R) for c in cells if (name, c, r) not in done]
    with Pool(jobs) as p, open(out, "a") as h:
        for rec in p.imap_unordered(one, todo):
            h.write(json.dumps(rec) + "\n"); h.flush()
