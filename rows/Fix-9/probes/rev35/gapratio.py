"""M2: every empty run that passes the 2h test, with its ratio run/local (the relative test's
statistic) and the rows beyond it, per law and n, on fresh seeds. Grid only."""
import sys, json, itertools, math
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
import cleverly.learners.density as dm

def runs(a, core):
    h = dm._width_cap(core); ordered = np.sort(a); median = float(np.median(a)); out = []
    for lower, higher in itertools.pairwise(core):
        parts = math.ceil((higher - lower) / h - 1e-9)
        if parts <= 1: continue
        cuts = np.linspace(lower, higher, parts + 1)
        counts = np.array([dm._count(ordered, x, y) - (0 if j == parts - 1 else dm._count(ordered, y, y))
                           for j, (x, y) in enumerate(itertools.pairwise(cuts))])
        upper = 0.5 * (lower + higher) > median
        j = 0
        while j < parts:
            if counts[j] > 0: j += 1; continue
            stop = j
            while stop < parts and counts[stop] == 0: stop += 1
            x0, x1 = float(cuts[j]), float(cuts[stop])
            if upper:
                below = int(np.searchsorted(ordered, x0, side="right"))
                local = x0 - float(ordered[max(below - dm.TAIL_ROWS, 0)])
                beyond = int(ordered.size - np.searchsorted(ordered, x1, side="left"))
            else:
                above = int(np.searchsorted(ordered, x1, side="left"))
                local = float(ordered[min(above + dm.TAIL_ROWS - 1, ordered.size - 1)]) - x1
                beyond = int(np.searchsorted(ordered, x0, side="right"))
            if x1 - x0 > 2.0 * h:
                out.append((round((x1 - x0) / local, 3), beyond, round(x0, 3), round(x1, 3)))
            j = stop
    return out

lawname, n, draws = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with open(f"gapratio_{lawname}_{n}.jsonl", "w") as fh:
    for d in range(draws):
        f = law.draw(lawname, n, stream_seed(study.STUDY, "rev35_gapratio", lawname, n, d))
        a = f["A"].to_numpy()
        core = dm._equal_mass_edges(a, dm.default_density_bins(a.size), None)
        fh.write(json.dumps({"draw": d, "runs": runs(a, core)}) + "\n")
