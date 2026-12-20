"""B5. Distinct times, cause-specific risk and a separate all-event target."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.exceptions import CapabilityError

sys.path.insert(0, str(Path(__file__).resolve().parent))
from journey_common import attempt, check, cl, compare, emit, loaded, run

N, SEED = 1800, 48005


def exercise(exact, competing):
    rng = np.random.default_rng(SEED)
    a = rng.integers(2, size=N)
    times = rng.geometric(.28-.12*a)
    code = 1+(rng.random(N) < (.27+.34*a))
    j = np.where(times <= 4, code if competing else 1, 0)
    f = pd.DataFrame(dict(a=a, t=np.minimum(times, 4), j=j, x=rng.normal(size=N)))
    grid = "continuous" if exact else (1, 2, 3, 4)
    causes = dict(causes={1:"relapse", 2:"death"}) if competing else {}
    study = cl.CausalStudy(f, design=cl.TimeToEvent(time="t", event="j", treatment="a",
        baseline=("x",), grid=grid, **causes))
    plans = {"treated": 1, "control": 0}
    if exact:
        q = cl.RegimeContrast(plans, reference="control", horizons=(2, 4))
        opts = {}
    else:
        # A contrast-only grid fit does not report the two levels needed by ratio().
        q = cl.RegimeMean(plans, horizons=(2, 4))
        opts = dict(outcome_learner=LinearRegression(), pseudo_learner=LinearRegression(),
            treatment_learner=LogisticRegression(), censoring_learner=LogisticRegression(),
            cross_fit=False)
    r = study.identify(q).estimate(random_state=SEED, **opts)
    b = loaded(r)
    check("risk table", r.to_frame().equals(b.to_frame()), grid=grid,
          competing=competing, names=list(b.estimates))

    def pair(t, cause=None):
        def key(arm):
            if cause:
                return f"cif_regimen[{arm}, {cause} @ t={t}]"
            return f"risk_regimen[{arm} @ t={t}]"
        return [key("treated"), key("control")]

    def ratio(t, cause, view):
        keys = pair(t, cause)
        live = r.ratio(*keys, view=view)
        e = b.ratio(*keys, view=view)
        complement = view == "survival"
        def level(v):
            return 1.-v.psi if complement else v.psi
        top, bottom = [r[k] for k in keys]
        expected = level(top)/level(bottom)
        log_curve = top.influence_curve/level(top) - bottom.influence_curve/level(bottom)
        compare("RR", e.psi, expected)
        compare("inverse RR", e.psi, 1./expected, different=True)
        compare("log curve", e.influence_curve, -log_curve if complement else log_curve)
        compare("wrong arm curve", e.influence_curve, log_curve if complement else -log_curve,
                different=True)
        prefix = "survival_" if complement else ""
        tag = ", "+cause if cause else ""
        alias = f"{prefix}rr_regimen[treated vs control{tag} @ t={t}]"
        check("ratio labels", live.to_frame().equals(e.to_frame()) and
              e.name == alias and e.scale == "ratio", alias=alias, rows=e.to_frame().to_dict("records"))
        if exact and not complement and alias in r.estimates:
            compare("stored risk ratio", e.psi, r[alias].psi)
        return e.psi

    if competing:
        a2 = attempt("relapse at two", lambda: ratio(2, "relapse", "risk"))
        a4 = attempt("relapse at four", lambda: ratio(4, "relapse", "risk"))
        d4 = attempt("death at four", lambda: ratio(4, "death", "risk"))
        compare("wrong time", a4, a2, different=True)
        compare("wrong cause", a4, d4, different=True)
        attempt("one cause complement", lambda: b.ratio(*pair(4, "relapse"), view="survival"),
                refusal=CapabilityError, hint="incidence")
        if exact:
            attempt("cross cause", lambda: b.ratio(pair(4, "relapse")[0], pair(4, "death")[1]),
                    refusal=CapabilityError, hint="one cause")
        def survival():
            keys = [pair(4, c)[0] for c in ("relapse", "death")]
            def derive(fit):
                return fit.contrast(lambda v: 1.-v.sum(), keys,
                    gradient=lambda v: -np.ones(2), name="event-free at four")
            s = derive(b)
            compare("event-free", s.psi, 1.-sum(r[k].psi for k in keys))
            compare("one cause only", s.psi, 1.-r[keys[0]].psi, different=True)
            compare("event-free curve", s.influence_curve, -sum(r[k].influence_curve for k in keys))
            check("same contrast", s.to_frame().equals(derive(r).to_frame()),
                  result=s.to_frame().to_dict("records"))
        attempt("both causes", survival)
    else:
        risk = attempt("risk ratio", lambda: ratio(4, None, "risk"))
        surv = attempt("survival ratio", lambda: ratio(4, None, "survival"))
        compare("wrong view", surv, risk, different=True)


if __name__ == "__main__":
    run(SEED, N, {"exact competing": lambda: exercise(True, True),
                  "grid competing": lambda: exercise(False, True),
                  "exact single": lambda: exercise(True, False),
                  "grid single": lambda: exercise(False, False)})
