"""End-to-end learned-regimen digests for one arm (run from the arm's worktree)."""
import hashlib, importlib.util, sys, warnings
import numpy as np
sys.path.insert(0, ".")
from tests.unit.test_longitudinal_learned_regimen import fit, panel
spec = importlib.util.spec_from_file_location("w", "/tmp/claude-0/j3/review/impl_walk.py")
w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)

def d(o):
    h = hashlib.sha256(); w.walk(o, h); return h.hexdigest()[:12]

cases = {
    "default": (dict(n=600, seed=4), {}),
    "folds5": (dict(n=600, seed=4), {"n_folds": 5, "random_state": 3}),
    "jobs2": (dict(n=600, seed=4), {"n_jobs": 2}),
    "small": (dict(n=150, seed=7), {}),
    "folds10": (dict(n=800, seed=9), {"n_folds": 10}),
}
for name, (pkw, over) in cases.items():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        r = fit(panel(**pkw), **over)
    rec = r.learned_regimen
    (f,) = r.fits.values()
    print(name, "est", d(dict(r.estimates)), "cov", d(np.asarray(r.covariance())),
          "ic", d(dict(r.influence_curves)), "fw", d([str(x) for x in r.fit_warnings]),
          "warn", d(sorted({f"{x.category.__name__}:{x.message}" for x in caught})),
          "rec", d(rec), rec.fold_rules.dtype, "asg", d(np.asarray(f.assignment)), flush=True)
