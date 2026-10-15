import numpy as np, sys
sys.path.insert(0, "tests/unit")
from tests.studies import mtp_pricing_common as common
from test_mtp_pricing_design import _node_one_hazard
for seed in (61,):
    frame = common.sample(int(sys.argv[1]), seed, 1)
    bins = 64
    hazard, edges, _ = _node_one_hazard(frame, bins)
    width = np.diff(edges); mid = 0.5*(edges[:-1]+edges[1:])
    for w1 in (-1.0, 0.3, 1.0):
      for l in (0.0, 1.0):
        rows = np.column_stack([np.full(bins, w1), np.full(bins, l), np.arange(bins)])
        h = hazard.predict_proba(rows)[:, 1]
        mass = h*np.concatenate([[1.0], np.cumprod(1-h)[:-1]])
        low, high = common.lower(l), common.upper(l)
        truth = common.tn_pdf(mid, common.price_mean(w1, l, 0.0), low, high)*width
        truth /= truth.sum()
        print(seed, w1, l, "TV %.3f" % (0.5*np.abs(mass-truth).sum()), "n_l", int((frame.L1==l).sum()), "w1 range", frame.W1.min().round(2), frame.W1.max().round(2))
