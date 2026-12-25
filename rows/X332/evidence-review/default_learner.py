"""The default plug-in rule with the package's default outcome library, on a rare binary outcome."""
import time
from small_fits import *
def data(n, s, py):
    r = np.random.default_rng(s); d = frame(n, s, True); d["Y"] = r.binomial(1, py, n).astype(float); return d
def go(tag, d, V=10, **kw):
    t = time.time()
    try:
        est = TMLE(learned_rule=LearnedRule(), n_folds=V, simultaneous=False, random_state=0, cross_fit=True, cv_evaluation=True, treatment_learner=LogisticRegression(), **kw)
        try:
            p = est.planned_fits(d, outcome="Y", treatment="A", covariates=["W1", "W2"]); p = "plan ok"
        except Exception as x: p = f"plan {type(x).__name__}: {str(x)[:80]}"
        f = est.fit(d, outcome="Y", treatment="A", covariates=["W1", "W2"]).single()
        e = f["ey_learned_rule[learned rule]"]; o = f"ok {e.psi:.4f} {e.std_error:.4f} [{e.ci[0]:.4f}, {e.ci[1]:.4f}] {e.inference} term={getattr(getattr(e,'folds',None),'added',None)}"
    except Exception as x: o = f"FAIL {type(x).__name__}: {str(x)[:100]}"
    print(tag, "| events", int(d.Y.sum()), "|", p, "|", o, f"{time.time()-t:.0f}s", flush=True)
if __name__ == "__main__":
  for n, py, V in ((200, .03, 10), (300, .02, 10), (500, .01, 10), (300, .02, 5)):
      for s in range(2): go(f"n={n} py={py} V={V} s={s}", data(n, s, py), V)
