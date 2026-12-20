"""B2. Saved EP and TMLE projections, fold-specific plug-in decisions."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.bases import Cosine, Linear, Modifiers, Sieve
from cleverly.estimators import TMLE
from cleverly.exceptions import CapabilityError, DataError
from cleverly.interventions import LearnedRule
from cleverly.interventions.learned import freeze_learned_rule, realized_arms

sys.path.insert(0, str(Path(__file__).resolve().parent))
from journey_common import attempt, check, cl, compare, emit, loaded, run

SEED, N = 48002, 1500
rng = np.random.default_rng(SEED)
x = rng.uniform(0., 2., N)
z = rng.uniform(-1., 1., N)
a = rng.integers(3, size=N)
y = a*(x-.8) + .2*z + np.clip(rng.standard_t(4, N), -4., 4.)
frame = pd.DataFrame(dict(x=x, z=z, a=a, y=y), index=30+rng.permutation(N))
new = pd.DataFrame(dict(x=[1.7, .18, .88, .36, 1.21], z=[.5, -.3, .8, .6, -.2]),
                   index=[5, 9, 3, 7, 2])
opts = dict(outcome_learner=LinearRegression(), treatment_learner=LogisticRegression(),
            outcome_by_arm=True, n_folds=3, random_state=SEED, q_bounds=(-6., 7.), n_jobs=1)


def curve(ep):
    study = cl.CausalStudy(frame, design=cl.PointTreatment(
        outcome="y", treatment="a", adjustment=("x", "z")))
    q = study.identify(cl.ConditionalContrast(Modifiers(["x"], domains={"x": (0., 2.)}),
        treatment=2, reference=0, model=None if ep else Linear(["x"])))
    grid = np.array([.11, .5, 1.25, 1.95])
    if ep:
        c = q.estimate("ep", sieve=Sieve(Cosine(["x"], 5), size=3), **opts)
    else:
        parent = q.estimate(**opts)
        c = parent.effect_curve(grid={"x": grid}, random_state=SEED)
    b = loaded(c)
    emit(method=b.fitted_method, status=b.status, inference=b.inference_status,
         target=b.target_sentence, terms=b.model.terms, model=type(b.model).__name__,
         population="2*(x-.8)", summary=str(b.summary())[:2000])
    check("curve labels", (b.fitted_method, b.status, b.status_reason, b.inference_status,
          b.model.terms, b.target_sentence, b.modifiers, b.model.basis) ==
          (c.fitted_method, c.status, c.status_reason, c.inference_status, c.model.terms,
           c.target_sentence, c.modifiers, c.model.basis))
    compare("coefficients", b.model.beta, c.model.beta, exact=True)
    compare("new rows", b.predict(new), c.predict(new))
    compare("reversed query", b.predict(new.iloc[::-1]), c.predict(new)[::-1])
    compare("wrong ordering", b.predict(new), c.predict(new)[::-1], different=True)
    attempt("outside domain", lambda: b.predict({"x": [2.01]}), refusal=DataError,
            hint="domain")
    if ep:
        attempt("EP interval", lambda: b.predict(new, interval=True), refusal=CapabilityError,
                hint="EP learner")
        check("EP no band or covariance", b.fitted_method == "ep" and b.inference_status ==
              "no_interval" and b.band is None and not hasattr(b.model, "covariance"))
        check("sieve", c.sieve == b.sieve and b.sieve.chosen == 3, record=str(b.sieve))
        attempt("rebuilt EP", lambda: compare("EPFit prediction",
                b.fit.effect_curve().predict(new), c.predict(new)))
        u = new.x.to_numpy()[:, None]/2.
        design = np.column_stack([np.ones(len(new)), np.sqrt(2.)*np.cos(np.pi*u*np.arange(1, 4))])
        compare("cosine design", b.model.design(new), design)
        compare("scaled EP", b.predict(new), np.clip(13.*(design @ c.model.beta), -13., 13.))
        return

    cov = parent.covariance()
    compare("saved covariance", b.model.covariance, c.model.covariance, exact=True)
    compare("parent covariance", b.model.covariance, cov)
    beta = np.array([e.psi for e in parent.estimates.values()])
    compare("parent beta", b.model.beta, beta)
    prediction = b.predict(new, interval=True)
    check("same pointwise intervals", prediction.equals(c.predict(new, interval=True)),
          rows=prediction.to_dict("records"))
    def design(v):
        return np.column_stack([np.ones(len(v)), v])
    def se(mat, sigma=cov):
        return np.sqrt(np.diag(mat @ sigma @ mat.T))
    mat = design(new.x)
    compare("projected mean", prediction.estimate, mat @ beta)
    compare("projected SE", prediction.std_err, se(mat))
    compare("independence control", prediction.std_err, se(mat, np.diag(cov.diagonal())),
            different=True)
    band = b.band
    compare("grid", band.grid["x"], grid, exact=True)
    check("band settings", all(getattr(band, k) == getattr(c.band, k)
          for k in ("kind", "alpha", "n_replicates", "critical_value", "support")),
          critical=band.critical_value, support=str(band.support))
    for attr in ("estimate", "lower", "upper"):
        compare("stored "+attr, getattr(band, attr), getattr(c.band, attr), exact=True)
    compare("grid center", band.estimate, design(grid) @ beta)
    compare("band width", band.upper-band.lower, 2*c.band.critical_value*se(design(grid)))
    compare("wrong critical value", band.upper-band.lower, 2*se(design(grid)), different=True)


def rule():
    def fit(df, policy):
        return TMLE(learned_rule=policy, keep_learners=True, cv_evaluation=True,
                    **opts).fit(df, treatment="a", outcome="y").single()
    r = fit(frame, LearnedRule())
    b = loaded(r)
    def scores(f, df):
        models = {int(k.arm): v for k, v in f.fitted_learners.items() if k.nuisance == "outcome"}
        return np.stack([np.column_stack([models[j][fold].predict(df[["x","z"]].to_numpy())
                                          for j in range(3)]) for fold in range(3)])
    def decisions():
        live, current = scores(r, new), scores(b, new)
        compare("new fold scores", current, live)
        compare("new fold actions", current.argmax(2), live.argmax(2), exact=True)
        compare("new actions shuffled", current.argmax(2), live[:, ::-1].argmax(2),
                different=True, exact=True)
        emit(actions=current.argmax(2), arms=b.extra["learned_rule"].arms)
        held = b.nuisance.folds.assignment
        frozen = freeze_learned_rule(b, fold_rules=True)
        trained = scores(b, frame).argmax(2)
        compare("all fold actions", trained.T, frozen.fold_rules[0], exact=True)
        compare("held out actions", trained[held, np.arange(N)], realized_arms(r.nuisance.regimes),
                exact=True)
    attempt("fold models", decisions)
    fixed = freeze_learned_rule(b)
    rows = np.array([50, 1, 20, 50, 1479, 6])
    compare("resampled actions", fixed.rows(rows).treat, realized_arms(r.nuisance.regimes)[rows],
            exact=True)
    compare("wrong assigned rows", fixed.rows(rows).treat,
            (realized_arms(r.nuisance.regimes)[rows]+1)%3, exact=True, different=True)
    def valid():
        replay = fit(frame, fixed)
        compare("own data", realized_arms(replay.nuisance.regimes), fixed.treat, exact=True)
    attempt("frozen original", valid)
    changed = frame.assign(x=2.-x)
    attempt("changed covariates", lambda: fit(changed, fixed), refusal=DataError, hint="row position")


if __name__ == "__main__":
    run(SEED, N, {"EP": lambda: curve(True), "projection": lambda: curve(False), "rule": rule})
