import hashlib, importlib.util, sys, warnings
import numpy as np
sys.path.insert(0, ".")
from tests.unit.test_longitudinal_learned_regimen import fit, panel
from tests.studies import _learned_regimen_law as law
spec = importlib.util.spec_from_file_location("w", "/tmp/claude-0/j3/review/impl_walk.py")
w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
def d(o):
    h = hashlib.sha256(); w.walk(o, h); return h.hexdigest()[:12]
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    with law.validation_rows():
        r = fit(panel(600, seed=4))
print("law est", d(dict(r.estimates)), "ic", d(dict(r.influence_curves)), "rec", d(r.learned_regimen), r.learned_regimen.fold_rules.dtype)
