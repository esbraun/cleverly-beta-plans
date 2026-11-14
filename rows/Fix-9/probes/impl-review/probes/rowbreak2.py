import sys
sys.path.insert(0, "/tmp/claude-0/fix9-ir/wt")
import numpy as np
import cleverly.learners.density as dm
from tests.unit import test_density_reconstruction as t
from tests import mtp_density_tails_law as law
frame = law.draw("U", 2000, 7700*2000+0+50000)
w1,w2,a,_ = law.columns(frame)
e = dm.bin_edges(a, dm.default_density_bins(2000))
p = law.through_clip(law.bin_probabilities("U", e, w1, w2))
u = law.upper("U", w1, w2)
i = int(np.argmin(u))
print("u", u[i], "edges near", e[(e>u[i]-1)&(e<u[i]+2)])
b = np.searchsorted(e, u[i]) - 1
print("p around u:", p[i, b-2:b+5])
import inspect; print(inspect.getsource(law.through_clip))
for floor in (1e-10, 0.0):
    k = dm._knots(p[i:i+1], e, dm.bin_occupancy(a, e), floor=floor)
    print(floor, "links:", k.link[0, b-2:b+4].astype(int), "capped", k.capped)
