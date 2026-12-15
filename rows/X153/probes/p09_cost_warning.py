"""P09: does a default greedy C-TMLE state its cost before running? CostWarning is raised to an
error so the fit stops before its first learner. Default learners, then a user learner."""
import sys, warnings; sys.path.insert(0, __file__.rsplit("/", 1)[0])
import numpy as np, pandas as pd
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE, CollaborativeTMLEMethod, CostWarning
warnings.simplefilter("error", CostWarning)
import signal, time
class Alarm(Exception): pass
def _h(*a): raise Alarm()
signal.signal(signal.SIGALRM, _h)
for n, p in ((100_000, 100), (2000, 20)):
    rng = np.random.default_rng(0); W = rng.normal(size=(n, p)); a = rng.binomial(1, expit(W[:, 0]))
    f = pd.DataFrame(W, columns=[f"x{j}" for j in range(p)]); f["A"] = a; f["Y"] = rng.binomial(1, expit(a + W[:, 1])).astype(float)
    st = CausalStudy(f, design=PointTreatment(outcome="Y", treatment="A", adjustment=tuple(f.columns[:p])))
    for tag, kw in (("default learners", {}), ("user learners", dict(outcome_learner=LogisticRegression(), treatment_learner=LogisticRegression()))):
        m = CollaborativeTMLEMethod()
        try:
            print(f"n={n} p={p} {tag}: planned", st.planned_fits(ATE(), method=m, **kw))
        except Exception as ex:
            print(f"n={n} p={p} {tag}: planned_fits {type(ex).__name__}: {str(ex)[:200]}")
        if n < 100_000 or tag == "default learners":
            try:
                t0 = time.time(); signal.alarm(240)
                st.estimate(ATE(), method=m, random_state=0, **kw); print("  fit finished, no warning")
            except CostWarning as w:
                print(f"  CostWarning after {time.time()-t0:.0f}s:", str(w)[:1200])
            except BaseException as ex:
                print(f"   {type(ex).__name__} after {time.time()-t0:.0f}s", str(ex)[:200])
            finally:
                signal.alarm(0)
