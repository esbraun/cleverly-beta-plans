from grid import *
from cleverly.estimators.serialize import dumps, loads
from cleverly.longitudinal import estimator as mod

warnings.simplefilter("ignore")
LTMLE._resolve_tilts = patch


def rev(t):
    (a, b), c = mixed(t)
    return (b, a), c


frame = panel().assign(id=np.arange(400) // 25)
frame["wt"] = np.where(frame.id == 3, 0.0, 1.0 + frame.id % 3)


def check(label, fn):
    print(label, flush=True)
    try:
        fn()
    except Exception as e:
        print(type(e).__name__, str(e)[:650])


def weight():
    a, b = pair(
        rev,
        k=5,
        v="jackknife",
        frame=frame,
        cols=dict(weights="wt", mechanism_law="target"),
        extra=[DynamicRegimen("control", (1, 1))],
    )
    saved = loads(dumps(a))

    def diff(r):
        return r.contrast(
            lambda x: x[0] - x[1],
            list(r.estimates)[:2],
            gradient=lambda x: np.array([1.0, -1.0]),
        )

    compare(diff(a), diff(saved))
    compare(diff(a), diff(b))
    print("saved", list(a.estimates), diff(a).psi, diff(a).ci)


check("5 folds", weight)
check("constant", lambda: pair(mixed, frame=frame.assign(Y=1.0), q_bounds=None))
check(
    "units",
    lambda: pair(
        mixed, frame=frame.assign(Y=100 * frame.Y + 30), q_bounds=(-870.0, 930.0)
    ),
)
check("one step", lambda: pair(mixed, max_iter=1, tol=1e-14))


def multi():
    d = frame.copy()
    d.A1 = np.random.default_rng(49).integers(0, 3, len(d))
    d.Y = d.W + d.A1 + d.A2 + np.random.default_rng(11).normal(size=len(d))
    d.P = 1 / 3

    def make(t):
        return mixed(
            Incremental({0: 1.0, 1: 3.0, 2: 2.0})
            if t is T
            else Stochastic(
                lambda h: np.tile([1 / 6, 0.5, 1 / 3], (len(h), 1)),
                "q",
                density_kind="known",
            )
        )

    pair(
        make,
        frame=d,
        cols=dict(treatment_probabilities={"A1": {0: "P", 1: "P", 2: "P"}}),
    )


check("multi", multi)
original_check = mod._check_tuned_declarations


def guard(regimens, data, folds):
    out = original_check(regimens, data, folds)
    for r in regimens:
        if not isinstance(r, DynamicRegimen):
            continue
        dep = [
            data.treatment_names[j]
            for j, node in enumerate(r.plan)
            if isinstance(node, FittedPolicy) or mod.tuned_maps(node)
        ]
        for j, node in enumerate(r.plan):
            if (
                dep
                and isinstance(node, Incremental)
                and not data.is_held_node(j + 1)
                and mod.divided_treatment_at(data, j + 1) is None
            ):
                raise mod.CapabilityError(
                    f"{r.label}: {data.treatment_names[j]} needs known target mechanism beside {dep}",
                    reason=mod.LTMLE_TILT_REFUSAL.reason,
                    alternative="Declare the target mechanism or supply a known stochastic policy.",
                )
    return out


mod._check_tuned_declarations = guard
for kw in [
    dict(cols=dict(treatment_probabilities=None)),
    dict(frame=frame, cols=dict(weights="wt", mechanism_law="sample")),
]:
    for make in (mixed, rev):
        nodes, c = make(T)
        check("guard", lambda: run(nodes, **kw))
        print(c)
