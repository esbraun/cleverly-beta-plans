import sys, time, warnings
sys.path.insert(0, "/tmp/claude-0/fix9-ir/wt")
import numpy as np
import cleverly.learners.density as dm
from tests.unit import test_density_reconstruction as t
from tests import mtp_density_tails_law as law
for name in ("G", "C", "S"):
    frame = law.draw(name, 20000, t._ic_seed("G", 20000, 0) if name == "G" else 12345)
    t0 = time.perf_counter(); res = t._fit(name, frame) if name != "S" else None; t1 = time.perf_counter()
    if res is None: continue
    d = res.nuisance.density
    d2 = dm.ConditionalDensity(d.bin_probabilities, d.edges, d.occupied, d.support)
    t2 = time.perf_counter(); d2._knots(); t3 = time.perf_counter()
    print(name, "fit s", round(t1-t0,2), "knots s", round(t3-t2,2), "B", d.n_bins, "passes", d.knot_passes, flush=True)
