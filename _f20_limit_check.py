import warnings
from tests.studies import canonical_mar_attributable as s
from tests.studies import mar_attributable_properties as p
warnings.simplefilter("ignore")
frame, _ = s.draw_from_seed(s.BINARY, 400_000, 7)
for configuration in ("treatment_wrong", "observation_wrong", "product_only"):
    r = p._fit(frame, configuration)
    lim = s.stack_limit(s.L1, **p.CONFIGURATIONS[configuration])
    print(configuration, round(r.psi("par"), 4), round(lim["par"], 4), round(r.psi("paf"), 4), round(lim["paf"], 4))
