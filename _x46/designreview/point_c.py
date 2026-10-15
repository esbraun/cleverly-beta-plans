import sys
import numpy as np
from scipy.stats import norm
sys.path.insert(0, "/home/claude/cleverly-tmle")
from tests.studies.canonical_full_refit_bootstrap import calibration_pass_probability as cpp
from tests.unit import test_longitudinal_repeated_crossfit_design as d
from tests.studies import longitudinal_repeated_crossfit_properties as p
for c in (1.0, 1.0692):
    for R in (2400, 6000):
        ex = (c**2 - 1) / (2 * (R - 1)) * R
        print(f"perfect calibration c={c} R={R}: {cpp(R, true_se_ratio=1.0, se_noise=np.sqrt(ex)):.4f}")
for c in (1.0, 1.0692):
    out = {}
    for label, (fs, sc, nm) in p.CALIBRATION.items():
        row = d.probe(d.SETS[sc], sc, nm)
        b, r = d.projected(row, p.FIT_SETS[fs][2])
        R = 6000
        cov = norm.cdf(1.959964 * r - b) - norm.cdf(-1.959964 * r - b)
        ex = (c**2 - 1) / (2 * (R - 1)) * R
        out[label] = cpp(R, true_se_ratio=r, coverage=cov, se_noise=np.sqrt(ex))
    print(f"c={c} point family independent={np.prod(list(out.values())):.4f}; D pairs once={np.prod([v for k,v in out.items() if not k.startswith('d_sdr')]):.4f}")
