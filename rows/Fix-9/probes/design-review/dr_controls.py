"""The DR controls as the study fits them (n = 8,000), on fresh seeds: bias in own SEs and coverage.
pre_fix: 300 draws (0.02 s each); both_wrong TMLE on G and T: DRAWS each (about 1 s each)."""
import sys
import numpy as np
from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from tests.studies import canonical_mtp_density_tails as study
from tests.studies.evidence.seeds import stream_seed

DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 60
z = []
for d in range(300):
    f = law.draw("G", 8000, stream_seed(study.STUDY, "review_prefix", d))
    est, se = fits.pre_fix_one_step("G", f)
    z.append((est - law.TRUTH["G"][0]) / se)
z = np.array(z)
print(f"pre_fix G: mean z {z.mean():+.3f} (se {z.std(ddof=1)/np.sqrt(z.size):.3f}), SD z {z.std(ddof=1):.3f}, coverage {np.mean(np.abs(z) <= 1.96):.3f} over {z.size}")
for name in ("G", "T"):
    z, cov = [], []
    for d in range(DRAWS):
        f = law.draw(name, 8000, stream_seed(study.STUDY, "review_bothwrong", name, d))
        fit = fits.fit_density(name, f, outcome="wrong", hazard="without_w1")
        z.append((fit.estimate - law.TRUTH[name][0]) / fit.std_error)
        lo, hi = fit.ci
        cov.append(lo <= law.TRUTH[name][0] <= hi)
    z = np.array(z)
    print(f"both_wrong {name} (TMLE): mean z {z.mean():+.3f} (se {z.std(ddof=1)/np.sqrt(z.size):.3f}), SD z {z.std(ddof=1):.3f}, coverage {np.mean(cov):.3f} over {z.size}")
