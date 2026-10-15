import numpy as np, sys
sys.path.insert(0, "tests/unit")
from tests.studies import mtp_pricing_common as common
import test_mtp_pricing_design as T

class Blind(common.SplineHazard):
    def _parts(self, X):
        history, position, below, top = super()._parts(X)
        x = np.asarray(X, dtype=float); index = np.rint(x[:, -1]).astype(int)
        edges = np.asarray(self.edges[0]); mid = 0.5*(edges[index]+edges[index+1])
        pos = (mid - edges[0])/(edges[-1]-edges[0])
        return history, pos, np.zeros(len(x), bool), index == edges.size - 2

for seed in (61, 62, 63):
    frame = common.sample(2000, seed, 1)
    out = {}
    for name, cls in (("declared", common.SplineHazard), ("blind", Blind)):
        orig = common.SplineHazard
        T.common.SplineHazard = cls
        hazard, edges, _ = T._node_one_hazard(frame, 64)
        T.common.SplineHazard = orig
        width = np.diff(edges); mid = 0.5*(edges[:-1]+edges[1:])
        for l in (0.0, 1.0):
            rows = np.column_stack([np.full(64, 0.3), np.full(64, l), np.arange(64)])
            h = hazard.predict_proba(rows)[:, 1]
            mass = h*np.concatenate([[1.0], np.cumprod(1-h)[:-1]])
            low, high = common.lower(l), common.upper(l)
            truth = common.tn_pdf(mid, common.price_mean(0.3, l, 0.0), low, high)*width; truth/=truth.sum()
            outside = mass[(edges[1:] <= low) | (edges[:-1] >= high)].sum()
            print(seed, name, l, "TV %.3f outside %.4f" % (0.5*np.abs(mass-truth).sum(), outside), flush=True)
