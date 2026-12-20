"""X157 label and request checks on fixed archived inputs. No Monte Carlo run."""
from pathlib import Path
import sys

archive = Path(sys.argv[1])
sys.path.insert(0, str(archive))
from _common import Incremental, LogisticRegression, cv, fit, np, pd, point_law
from cleverly.interventions import Stochastic
from sklearn.preprocessing import PolynomialFeatures
from sklearn.pipeline import make_pipeline


def attempt(title, action):
    try:
        value = action()
    except Exception as error:
        print(title, "raised", type(error).__name__, str(error)[:650])
        return None
    print(title, "returned", value)
    return value


def requests():
    # The original constructs the bad estimand outside its exception handler.
    p = archive / "p01_single_incremental.py"
    env = {}
    exec(compile(p.read_text().split('run("IncrementalEffect one intervention"')[0],
                 str(p), "exec"), env)
    study = cv.CausalStudy(env["df"], design=cv.PointTreatment(
        treatment="A", outcome="Y", adjustment=("W",)))
    for title, build in [
        ("one, expect refusal", lambda: cv.IncrementalEffect([Incremental(2.0)])),
        ("one horizon, expect refusal",
         lambda: cv.IncrementalEffect([Incremental(2.0)], horizons=(1,))),
        ("one mean, expect rows", lambda: cv.IncrementalMean([Incremental(2.0)])),
        ("two, expect rows", lambda: cv.IncrementalEffect(
            [Incremental(1., name="obs"), Incremental(2., name="dbl")]))
    ]:
        obj = attempt(title, build)
        if obj is None:
            continue
        opts = dict(outcome_learner=LogisticRegression(),
                    treatment_learner=LogisticRegression(), random_state=0)
        attempt("  plan", lambda: study.identify(obj).planned_fits(**opts))
        attempt("  result", lambda: study.estimate(obj, **opts).to_frame().to_string())


def swapped():
    # The archived point witness uses this law and in-sample fit.
    frame, g, _ = point_law(3000, seed=3)
    frame["p0"], frame["p1"] = g[:, 0], g[:, 1]
    opts = dict(outcome_learner=LogisticRegression(C=1e6, max_iter=1000),
                treatment_learner=LogisticRegression(C=1e6, max_iter=1000),
                cross_fit=False, random_state=0)
    for arms in (2, 3):
        f = frame if arms == 2 else point_law(3000, seed=3, arms=3)[0]
        s = cv.CausalStudy(f, design=cv.PointTreatment(
            outcome="Y", treatment="A", adjustment=("W1", "W2", "W3")))
        def estimate(density):
            rule = Stochastic(density, "probe", density_kind="known")
            r = s.estimate(cv.RegimeMean([rule]), **opts)
            e, = r.estimates.values()
            return float(e.psi), float(e.std_error), e.support.label, e.support.row

        q = np.array([.3, .7] if arms == 2 else [.2, .1, .7])
        def matrix(w):
            return np.tile(q, (len(w), 1))

        print("arms", arms, "expect frame = positional, mutation distinct")
        a = attempt("positional", lambda: estimate(matrix))
        b = attempt("swapped frame", lambda: estimate(
            lambda w: pd.DataFrame({k: np.full(len(w), q[k]) for k in reversed(range(arms))})))
        c = attempt("mutated array", lambda: estimate(lambda w: matrix(w)[:, ::-1]))
        attempt("bad labels, expect refusal", lambda: estimate(
            lambda w: pd.DataFrame(matrix(w), columns=list("bca")[:arms])))
        if a and b and c:
            print("same psi and SE", np.allclose(a[:2], b[:2], rtol=0, atol=1e-10),
                  "control separates", abs(a[0]-c[0]) > 1e-4)


def odds():
    # Only the first historical input, and only support. Never execute p06's main.
    for overlap in (1., 3.):
        frame, _, _ = point_law(2000, seed=10_000, overlap=overlap)
        for deltas in ((.5, 2., 20., 1000.), (.5, 2.), (1000.,), (1e-8,), (.499,), (2.001,)):
            def labels():
                tilts = [Incremental(1.)] + [Incremental(d, name=f"d{d:g}") for d in deltas]
                q = make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False),
                                  LogisticRegression(C=1e6, max_iter=2000))
                r = fit(frame, tilts, outcome_learner=q)
                return [(k, v.support.label, v.support.row, str(v.support)[:450])
                        for k, v in r.estimates.items() if k.startswith("ey_ipsi[")]
            print("overlap", overlap, "deltas", deltas, "expect T23 only in [.5,2]")
            attempt("mean labels", labels)


np.random.seed(0)
requests()
swapped()
odds()
