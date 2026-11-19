"""Refit oracle-hazard IC gaps at 20,000 under the branch's grid and the shipped one.

usage: c_refit.py pilot|fresh LAW lane n_lanes R out.json
pilot: the ic_gap_tail_<LAW>_n20000 pilot draws; the shipped gap is read from pilot.csv.gz and
  only draws whose edges change are refitted.
fresh_changed / fresh_unchanged: only the draws whose edges change / do not.
fresh: stream_seed(STUDY, "pilot_read_fresh", LAW, 20000, r) for r < R; every draw is fitted
  on the branch grid, and the changed ones again with the shipped _refine patched in."""
import sys, importlib.util, json, warnings, time
sys.path.insert(0, "/home/user/cleverly-tmle")
warnings.simplefilter("ignore")
import numpy as np, pandas as pd
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits, mtp_density_tails_pilot as pilot, canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
from cleverly.learners import density as new
spec = importlib.util.spec_from_file_location("cleverly.learners._density_shipped", "/home/user/cleverly-beta-plans/rows/Fix-9/probes/pilot-read/density_shipped.py")
old = importlib.util.module_from_spec(spec); old.__package__ = "cleverly.learners"; sys.modules[spec.name] = old; spec.loader.exec_module(old)
mode, name, lane, lanes, R, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
N = 20_000
branch_refine = new._refine
def gap(frame, shipped):
    new._refine = old._refine if shipped else branch_refine
    try:
        return fits.ic_gap(name, frame, fits.fit_density(name, frame))
    finally:
        new._refine = branch_refine
rows = []
if mode == "pilot":
    d = pd.read_csv("/home/user/cleverly-tmle/tests/canonical/mtp_density_tails/pilot.csv.gz")
    label = f"ic_gap_tail_{name}_n20000"
    recorded = d[d.label == label].set_index("replicate")["ratio_error"]
for r in range(lane, R, lanes):
    seed = pilot.seed(label, r) if mode == "pilot" else stream_seed(study.STUDY, "pilot_read_fresh", name, N, r)
    frame = law.draw(name, N, seed)
    a = frame["A"].to_numpy(); b = new.default_density_bins(N)
    changed = not np.array_equal(old.bin_edges(a, b), new.bin_edges(a, b))
    if mode == "pilot":
        if not changed: continue
        shipped = float(recorded[r]); fixed = gap(frame, False)
    elif mode == "fresh_changed":
        if not changed: continue
        fixed = gap(frame, False); shipped = gap(frame, True)
    elif mode == "fresh_unchanged":
        if changed: continue
        fixed = shipped = gap(frame, False)
    else:
        fixed = gap(frame, False); shipped = gap(frame, True) if changed else fixed
    rows.append({"r": r, "changed": bool(changed), "shipped": shipped, "fixed": fixed})
    if changed: print(r, f"{shipped:.4f} -> {fixed:.4f}", flush=True)
json.dump(rows, open(out, "w"))
print("done", len(rows), "exceed shipped", sum(x["shipped"] > 0.10 for x in rows), "fixed", sum(x["fixed"] > 0.10 for x in rows))
