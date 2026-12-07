"""X151-F1 plan rev 5, the pre-D2 check: cand5.one on seeds "pre2:" (disjoint from d1:, fable:, d2:).

  PYTHONPATH=<cleverly 7fec4e78>/src python pre2.py OUTDIR CELL START R

writes OUTDIR/CELL.START.pkl; concatenate the shards' lists into OUTDIR/CELL.pkl for rank6.py."""
import os, sys, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cand5
cand5.D.SEED_PREFIX = "pre2:"
outdir, cellname, start, R = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
cell = cand5.C.BY_NAME[cellname]
reps = []
for i in range(start, start + R):
    try:
        reps.append(cand5.one(cell, i))
    except Exception as ex:
        reps.append({"error": f"{type(ex).__name__}: {str(ex)[:200]}"})
pickle.dump(reps, open(os.path.join(outdir, f"{cellname}.{start}.pkl"), "wb"))
print("done", cellname, start, len(reps), flush=True)
