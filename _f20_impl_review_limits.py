import warnings
import numpy as np
import cleverly
from tests.studies import canonical_mar_attributable as study
from tests.studies import mar_attributable_properties as p
assert "cleverly-tmle-beta-f20" in cleverly.__file__
warnings.simplefilter("ignore")
frame = study.laws.sample(study.L1, 1_000_000, 987654)
truth = study.TRUTHS[study.BINARY]
for config in ("treatment_wrong", "observation_wrong", "product_only", "mechanisms_correct"):
    r = p._fit(frame, config)
    limit = study.stack_limit(study.L1, **p.CONFIGURATIONS[config])
    print(config, {n: (round(r.psi(n) - truth[n], 4), round(limit[n] - truth[n], 4), round(r[n].std_error, 4)) for n in ("ey_obs", "ey0", "par")})
