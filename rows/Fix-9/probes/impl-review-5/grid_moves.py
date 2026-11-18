"""Per pilot draw of the grid- and cluster-reading labels that the edge census did not cover:
a digest of bin_edges and the three cluster flags.  Run under two src trees and diff."""
import sys, json, hashlib, warnings
warnings.simplefilter("ignore")
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_pilot as pilot
from tests.studies import mtp_density_tails_fits as fits
from cleverly.learners import density as dm
out = {}
labels = [l for l, (k, c, n, d) in pilot.PILOTS.items()
          if (k in {"boosting", "logistic", "stacked", "learned"}) or k == "cluster" or (k == "ic_gap" and n == 20000)]
for label in labels:
    kind, case, n, draws = pilot.PILOTS[label]
    for r in range(draws):
        a = law.draw(fits.law_of(case), n, pilot.seed(label, r))["A"].to_numpy()
        rec = []
        if kind in {"boosting", "logistic", "stacked", "learned"}:
            e = dm.bin_edges(a, dm.default_density_bins(n))
            rec.append(hashlib.md5(np.asarray(e).tobytes()).hexdigest()[:10])
        if kind in {"cluster", "ic_gap"}:
            rec += [int(fits.warns(a)), int(fits.warns_gap_disabled(a)), int(fits.warns_eager(a))]
        out[f"{label}:{r}"] = rec
    print(label, draws, file=sys.stderr, flush=True)
json.dump(out, open(sys.argv[1], "w"))
