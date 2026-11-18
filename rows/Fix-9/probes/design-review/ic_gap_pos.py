"""The shipped ic_gap positives at b053ebca on fresh review seeds: 40 draws at 2,000 and 15 at
20,000 per gated law, and the three clauses' pass probabilities at the declared counts (80, 30)
by resampling (the medians) and a plug-in lognormal (the 20,000 maximum)."""
import numpy as np
from scipy.stats import norm
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from tests.studies import mtp_density_tails_properties as P
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed

rng = np.random.default_rng(3)
for name in study.GAP_GATED:
    out = {}
    for n, draws in ((2000, 40), (20000, 15)):
        g = []
        for d in range(draws):
            f = law.draw(name, n, stream_seed(study.STUDY, "review_gappos", name, n, d))
            g.append(fits.ic_gap(name, f, fits.fit_density(name, f)))
        out[n] = np.array(g)
    m2 = np.median(rng.choice(out[2000], (20000, 80)), axis=1)
    m20 = np.median(rng.choice(out[20000], (20000, 30)), axis=1)
    logs = np.log(out[20000])
    each = norm.cdf((np.log(P.GAP_BOUND_LARGE[name]) - logs.mean()) / logs.std(ddof=1)) ** 30
    print(f"{name}: med2k {np.median(out[2000]):.4f} med20k {np.median(out[20000]):.4f} max20k {out[20000].max():.4f} "
          f"fall {np.median(out[20000]) / np.median(out[2000]):.3f} | P(fall) {np.mean(m20 <= P.GAP_FALL * m2):.3f} "
          f"P(2k bound) {np.mean(m2 <= P.GAP_BOUND_SMALL[name]):.3f} P(each 20k, plug-in) {each:.3f}", flush=True)
