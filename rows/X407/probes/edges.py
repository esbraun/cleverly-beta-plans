from grid import *
from cleverly.estimators.serialize import dumps, loads

warnings.simplefilter("ignore")
LTMLE._resolve_tilts = patch


def attempt(label, fn):
    print(label, flush=True)
    try:
        fn()
    except Exception as e:
        print(type(e).__name__, str(e)[:240], flush=True)


def tuned(code, k, v=None, repeats=1):
    nodes, kw = case(code)
    pair(
        lambda t: (tuple(t if z is T else z for z in nodes), []),
        k=k,
        v=v,
        repeats=repeats,
        **kw,
    )


for code in ["TD", "DT", "TP", "PT"]:
    attempt(code, lambda: tuned(code, 5, repeats=2 if "P" in code else 1))
attempt("single", lambda: tuned("TP", 1))
attempt("pop J", lambda: tuned("TP", 5, "jackknife"))


def rev(t):
    (a, b), calls = mixed(t)
    return (b, a), calls


frame = panel()
frame["wt"] = np.where(frame.id == 3, 0.0, 1.0 + frame.id % 3)


def weight():
    a, b = pair(
        rev,
        v="jackknife",
        frame=frame,
        cols=dict(weights="wt", mechanism_law="target"),
        extra=[DynamicRegimen("control", (1, 1))],
    )
    saved = loads(dumps(a))
    for x, y in zip(a.estimates.values(), saved.estimates.values()):
        compare(x, y)
    print("saved")


attempt("weight", weight)
for kw in [
    dict(cols=dict(treatment_probabilities=None)),
    dict(frame=frame, cols=dict(weights="wt", mechanism_law="sample")),
    dict(repeats=2),
    dict(frame=frame.assign(Y=1.0)),
    dict(max_iter=1, tol=1e-14),
]:
    n, c = mixed(T)

    def trial():
        a = est(run(n, **kw))
        print(a.psi, a.inference)

    attempt(list(kw), trial)
    print(c)


def varying():
    def g(w):
        return np.where(w > 0, 0.8, 0.2)

    p = g(frame.W)

    def make(t):
        if t is S:

            def density(h):
                z = g(h["W"])
                return np.column_stack([(1 - z) / (1 + z), 2 * z / (1 + z)])

            t = Stochastic(density, "q", density_kind="known")
        return mixed(t)

    a, b = pair(
        make,
        frame=frame.assign(G=p, B=1 - p, A1=np.random.default_rng(71).binomial(1, p)),
        cols=dict(treatment_probabilities={"A1": {0: "B", 1: "G"}}),
    )


attempt("vary", varying)
for delta in [0.001, 1.0, 1000.0]:

    def limit():
        def make(t):
            q = delta / (1 + delta)
            return mixed(
                Incremental(delta)
                if t is T
                else Stochastic(
                    lambda h: np.tile([1 - q, q], (len(h), 1)),
                    "q",
                    density_kind="known",
                )
            )

        pair(make)

    attempt(delta, limit)
