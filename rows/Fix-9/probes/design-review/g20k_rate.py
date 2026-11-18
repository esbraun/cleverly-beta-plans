"""Law G at n = 20,000, oracle hazard, shipped reading: how often one draw's ic_gap exceeds the
0.10 bound, on DRAWS fresh review seeds; and the share of draws whose grid isolates the sample
maximum in a one-row end bin."""
import sys
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed
import cleverly.learners.density as dm

DRAWS = int(sys.argv[1])
gaps, thin = [], []
for d in range(DRAWS):
    f = law.draw("G", 20000, stream_seed(study.STUDY, "review_g20k_rate", d))
    a = f["A"].to_numpy()
    e = dm.bin_edges(a, dm.default_density_bins(a.size))
    top = np.sum(a >= e[-2]); bottom = np.sum(a < e[1])
    thin.append(min(top, bottom) == 1)
    gaps.append(fits.ic_gap("G", f, fits.fit_density("G", f)))
gaps = np.array(gaps); thin = np.array(thin)
k = int(np.sum(gaps > 0.10))
print(f"G 20,000: {DRAWS} draws; gap > 0.10 in {k}; > 0.06 in {int(np.sum(gaps > 0.06))}; one-row end bin in {int(thin.sum())}; "
      f"median {np.median(gaps):.4f}; largest {np.round(np.sort(gaps)[-4:], 4)}")
print(f"gaps of the one-row-end-bin draws: {np.round(gaps[thin], 4)}")
from scipy.stats import betabinom
print(f"P(none of 30 above 0.10), Jeffreys predictive from {k}/{DRAWS}: {betabinom.cdf(0, 30, k + .5, DRAWS - k + .5):.3f}")
