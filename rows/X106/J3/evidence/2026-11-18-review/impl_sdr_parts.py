import hashlib, sys, warnings
import numpy as np
sys.path.insert(0, ".")
sys.path.insert(0, "/tmp/claude-0/j3/review")
from tests.unit.test_survival_drtmle import container, fit, sample_frame
import importlib.util
spec = importlib.util.spec_from_file_location("w", "/tmp/claude-0/j3/review/impl_walk.py"); w = importlib.util.module_from_spec(spec); spec.loader.exec_module(w)
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    r = fit(container(sample_frame(800, 11, n_times=5)), horizons=[1.0, 3.0, 5.0])
def d(o):
    h = hashlib.sha256(); w.walk(o, h); return h.hexdigest()[:12]
print("psi", d(np.asarray(r.psi)), "cov", d(np.asarray(r.covariance)))
ic = r.influence_curves
print("ic", type(ic).__name__, d(ic if isinstance(ic, np.ndarray) else dict(ic)))
print("warn", d([str(x) for x in r.fit_warnings]), [str(x)[:100] for x in r.fit_warnings][:3])
for key, rec in dict(r.drift).items():
    print(key, d(rec), "eps", d(rec.epsilon), "red", d(rec.reductions), "scores", d(rec.scores), rec.n_iter)
