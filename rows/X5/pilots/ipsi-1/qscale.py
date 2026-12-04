"""X5 PR 2 diagnosis of the flagged q-cell te rows: paired q-cell minus truth, by n.
Usage: qscale.py <n> <R> <jobs> <out.jsonl> [cells]. Seeds: SeedSequence over a private label."""
import json, sys, zlib, numpy as np
from multiprocessing import Pool
from tests.studies import _mediation_incremental_law as law
from tests.studies import mediation_incremental_pilot as pilot
N, R, J, OUT = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
CELLS = tuple(sys.argv[5].split()) if len(sys.argv) > 5 else ("truth", "q1", "q2")
def one(r):
    ss = np.random.SeedSequence([zlib.crc32(b"x5i-qdiag"), N, r])
    sample, fit = (int(x) for x in ss.generate_state(2) % (2**31))
    frame = law.LAWS["S"].draw(N, sample)
    fits = pilot.fit_cells("S", CELLS, frame, fit)
    return {"r": r, "n": N, "est": {c: {k: v[0] for k, v in f["readings"].items()} for c, f in fits.items() if "readings" in f}}
if __name__ == "__main__":
    with Pool(J) as p, open(OUT, "a") as h:
        for rec in p.imap_unordered(one, range(R)):
            h.write(json.dumps(rec) + "\n"); h.flush()
