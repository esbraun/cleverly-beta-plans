"""B1. A changed arm after priming the assessment cache on clustered MAR data."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from cleverly.exceptions import CapabilityError

sys.path.insert(0, str(Path(__file__).resolve().parent))
from journey_common import attempt, check, cl, compare, emit, loaded, run

SEED, N = 48001, 3600


def hospital():
    rng = np.random.default_rng(SEED)
    site = rng.integers(90, size=N)
    x = rng.uniform(-1, 1, N)
    a = rng.integers(3, size=N)
    observed = rng.binomial(1, .59 + .13*a - .12*x)
    y = rng.binomial(1, .15 + .1*a + .08*x)
    w = (1 + (site % 4)/3)*(1 + .6*x)
    df = pd.DataFrame(dict(site=site, w=w, x=x, a=a, m=observed,
                           y=np.where(observed, y, np.nan)), index=55+rng.permutation(N))
    q = cl.CausalStudy(df, design=cl.PointTreatment(treatment="a", outcome="y",
        adjustment=("x",), cluster="site", missingness="m", weights="w")).identify(
            cl.ATE(reference=1))
    model = LogisticRegression(max_iter=500)
    r = q.estimate(outcome_learner=model, treatment_learner=model, missingness_learner=model,
                   random_state=SEED, cross_fit=False, g_bounds=(.001, .999),
                   nuisance_bound=.001, n_jobs=1)
    names = {int(k.value): name for name, k in r.parameter_keys.items()}
    emit(aliases=names, populations={"0 vs 1": -.1, "2 vs 1": .1}, observed=int(observed.sum()))
    # The estimator stores unbounded probabilities. Require all bounds inactive.
    n = r.nuisance
    check("arm order", tuple(n.propensity.arms) == tuple(n.arms) == (0, 1, 2))
    p, m = n.propensity.values.copy(), n.missingness.copy()
    check("interior", min(p.min(), m.min()) > .001 and max(p.max(), m.max()) < .999,
          propensity=[p.min(), p.max()], observation=[m.min(), m.max()])
    def representer(j, prob=m, indicator=observed):
        h = p*prob
        return indicator*((a == j)/h[:, j] - (a == 1)/h[:, 1])

    def read(fit, j, tag):
        name = names[j]
        e = fit.sensitivity.elements(estimand=name, nu2_estimator="plugin")
        check(tag+" target", e.estimand == name and e.nu2_estimator == "plugin",
              returned=e.estimand, psi=fit[name].psi, status=fit[name].support.label)
        expected = representer(j)
        compare(tag+" denominator", e.riesz_representer, expected)
        compare(tag+" omit observation", e.riesz_representer, representer(j, 1.), different=True)
        compare(tag+" omit mask", e.riesz_representer, representer(j, indicator=1.), different=True)
        compare(tag+" other arm", e.riesz_representer, representer(2-j), different=True)
        compare(tag+" weighted moment", e.nu2, np.average(expected**2, weights=w))
        compare(tag+" unweighted", e.nu2, np.mean(expected**2), different=True)
        compare(tag+" observed only", e.nu2, np.average(expected**2, weights=w*observed),
                different=True)
        return e

    attempt("prime 0 vs 1", lambda: read(r, 0, "warm"))
    b = loaded(r)
    check("same parameters", r.parameter_keys == b.parameter_keys and r.to_frame().equals(b.to_frame()))
    compare("saved treatment", b.nuisance.propensity.values, p, exact=True)
    compare("saved observation", b.nuisance.missingness, m, exact=True)
    attempt("loaded 2 vs 1", lambda: read(b, 2, "loaded"))
    attempt("live 2 vs 1", lambda: read(r, 2, "live"))
    attempt("ambiguous", lambda: b.sensitivity.elements(estimand="ate"), refusal=CapabilityError,
            hint="ate")

    def tilt():
        opts = dict(estimands=(names[2],), gamma=(0., .7))
        def response(fit, sign):
            t = fit.sensitivity.missingness(arm_gamma={0: 0., 1: 0., 2: sign}, **opts)
            emit(direction=sign, descriptive=t.descriptive, table=t.to_frame().to_dict("records"))
            return t.to_frame().sort_values("gamma")
        pos = response(b, 1.)
        check("loaded directed tilt", pos.equals(response(r, 1.)) and
              list(pos.estimand) == [names[2]]*2)
        compare("MAR", pos.psi.iloc[0], r[names[2]].psi)
        neg = response(b, -1.)
        check("direction changes response", neg.psi.iloc[1] < pos.psi.iloc[0] < pos.psi.iloc[1])
    attempt("tilt", tilt)


if __name__ == "__main__":
    run(SEED, N, {"hospital": hospital})
