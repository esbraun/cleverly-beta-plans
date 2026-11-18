"""Where one stacked-density draw spends its time: every library learner's fit is timed with
its design shape, and the Python stack is dumped every 60 s.  Usage: stacked_profile.py LAW."""
import faulthandler
import sys
import time
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegressionCV

LAW = sys.argv[1]
faulthandler.dump_traceback_later(60, repeat=True, file=sys.stderr)
for cls in (HistGradientBoostingClassifier, RandomForestClassifier, LogisticRegressionCV):
    original = cls.fit
    def timed(self, X, y, *a, _orig=original, _name=cls.__name__, **k):
        t = time.perf_counter()
        out = _orig(self, X, y, *a, **k)
        X = np.asarray(X)
        extra = ""
        if _name == "LogisticRegressionCV":
            extra = f" n_iter max {np.max(self.n_iter_)} (cap {self.max_iter})"
        print(f"{time.perf_counter():.0f} {_name}.fit {X.shape} {time.perf_counter() - t:.1f}s col max|z| "
              f"{np.max(np.abs((X - X.mean(0)) / (X.std(0) + 1e-12)), axis=0).round(1).tolist()}{extra}", flush=True)
        return out
    cls.fit = timed

from tests import mtp_density_tails_law as law
from tests.studies import mtp_density_tails_fits as fits
from tests.studies import mtp_density_tails_pilot as pilot
frame = law.draw(LAW, 2000, pilot.seed(f"stacked_{LAW}", 0))
t0 = time.perf_counter()
reading = fits.learned_density(LAW, frame, "stacked")
print(f"done: ratio error {reading.error:.3f} in {time.perf_counter() - t0:.0f} s", flush=True)
