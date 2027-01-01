from events import *
from cleverly.longitudinal import DynamicRegimen, LTMLE
from sklearn.linear_model import LogisticRegression, LinearRegression


def stress(n, j, late=False):
    rng = np.random.default_rng([27010122, n, j])
    L = np.repeat([0, 1], [n + n // 6, 28])
    i = np.arange(len(L))
    a = (i % 7 == 6).astype(int)
    w = (i // 7 % 100 == 1).astype(int)
    f = pd.DataFrame(
        dict(
            W=np.tile(w, 2),
            L2=np.tile(L, 2),
            B=np.repeat([1, 0], len(L)),
            A=np.tile(a, 2),
        )
    )
    f["C1"] = f["C2"] = 1
    f.loc[len(f) - 1, "C2"] = 0
    y = np.zeros(len(f))
    y[np.flatnonzero(L + a == 0)] = rng.binomial(1, 42 / n, n)
    v = rng.integers(2)
    y[np.flatnonzero(L * a)] = v
    y[-1] = np.nan
    f["Y1"] = 0
    f["Y2"] = y
    rule = DynamicRegimen("mix", (1, lambda h: h["L2"]), rule_kind="known")
    truth = 54 / (n + 24)
    r = LTMLE(
        {"mix": rule},
        pseudo_learner=LinearRegression() if late else None,
        outcome_learner=LogisticRegression(),
        treatment_learner=LogisticRegression(),
        censoring_learner=LogisticRegression(),
        n_folds=1,
        random_state=0,
        survival_model="hazard",
        targeting="one_step" if late else "iterative",
        simultaneous=False,
    ).fit(
        f,
        outcome=["Y1", "Y2"],
        treatment=["B", "A"],
        censoring=["C1", "C2"],
        baseline=["W"] if late else ["W", "L2"],
        time_varying=[[], ["L2"]] if late else None,
    )
    a = r.estimates["risk_regimen[mix @ t=2]"]
    p = a._before_level or a
    fit = r.fits["mix @ t=2"]
    ok = p.supplies_inference
    masks = [
        b.rows
        for b in fit.hazard_boundary
        if b.time == 2 and b.order is not None and b.mass is not None
    ]
    paid = any(np.all(m[np.flatnonzero(L * (i % 7 == 6))]) for m in masks)
    return (
        v,
        len(fit._level_hits),
        p.inference,
        int(paid),
        int(ok),
        int(ok and p.ci[0] <= truth <= p.ci[1]),
        p.psi,
        p.node.node_variance if p.node else 0,
    )


if __name__ == "__main__":
    for n in (2400, 18000):
        run("late-" + str(n), 2, lambda j: stress(n, j, True))
        run("stress-" + str(n), 12, lambda j: stress(n, j))
