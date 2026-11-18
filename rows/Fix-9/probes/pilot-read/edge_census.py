"""Which pilot draws does the proposed thin-stretch bound change?  Compares the grid edges of the
shipped refinement (density_shipped.py, from 5b6867c5) with the branch's, on every pilot draw of
the oracle-hazard labels and on fresh seeds."""
import sys, importlib.util, json
sys.path.insert(0, "/home/user/cleverly-tmle")
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot, canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
from cleverly.learners import density as new
import cleverly.learners
spec = importlib.util.spec_from_file_location("cleverly.learners._density_shipped", sys.argv[1]); old = importlib.util.module_from_spec(spec); old.__package__ = "cleverly.learners"; sys.modules[spec.name] = old; spec.loader.exec_module(old)
labels = [l for l, (k, *_ ) in pilot.PILOTS.items() if k in {"ic_gap", "ic_gap_tail", "density", "dr"}]
changed = {}
for label in labels:
    kind, case, n, draws = pilot.PILOTS[label]
    reps = range(draws if kind not in {"density", "dr"} else 1200 if kind == "density" else 800)
    hit = []
    for r in reps:
        a = law.draw(case, n, pilot.seed(label, r))["A"].to_numpy()
        b = new.default_density_bins(n)
        e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
        if e0.shape != e1.shape or not np.array_equal(e0, e1):
            hit.append(r)
    changed[label] = hit
    print(label, len(reps), "changed", len(hit), hit[:20], flush=True)
fresh = {}
for name in law.LAWS:
    for n in (2_000, 20_000):
        hit = 0
        R = 3000 if n == 20_000 else 2000
        for r in range(R):
            a = law.draw(name, n, stream_seed(study.STUDY, "pilot_read_fresh", name, n, r))["A"].to_numpy()
            b = new.default_density_bins(n)
            e0, e1 = old.bin_edges(a, b), new.bin_edges(a, b)
            hit += int(e0.shape != e1.shape or not np.array_equal(e0, e1))
        fresh[f"{name}_{n}"] = (hit, R)
        print("fresh", name, n, hit, "of", R, flush=True)
json.dump({"pilot": changed, "fresh": fresh}, open(sys.argv[2], "w"))
