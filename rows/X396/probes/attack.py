import numpy as np
import pandas as pd
from cleverly.estimators.serialize import dumps, loads
from cleverly.inference.influence import _over_limit
from cleverly.interventions import Stochastic
from reproduce import AdaptiveIPTW, Rule, Static, contrast, laws
from trial import addition, blocks, draws


def case(mode, form, i=4, n=4000):
    draws.clear()
    rng = np.random.default_rng([3533, n, i])
    S = rng.binomial(1, 0.05, n)
    A = rng.binomial(1, 0.1, n)
    Y = rng.binomial(1, np.where(S, 0.1, 0.2))
    X = rng.normal(size=n)
    g = np.tile([0.9, 0.1], (n, 1))
    opts = dict(
        random_state=i,
        cross_fit=True,
        n_folds=5,
        form=form,
        simultaneous=False,
        reduced_outcome_learner=laws.DesignBasisGLM(1),
    )
    kw = dict(treatment_probabilities=g)
    rule = Rule(lambda w: np.asarray(w["S"]).astype(int), name="d", rule_kind="known")
    if mode == "none":
        rule = Rule(lambda w: np.zeros(len(w)), name="d", rule_kind="known")
    if mode == "empty":
        S[A == 1] = 0
    if mode == "constant":
        Y[A == 1] = 0
    if mode == "cluster":
        kw.update(id="id")
    if mode == "strata":
        kw.update(strata=["Z"])
    if mode == "cap":
        opts.update(max_iter=1, tol=1e-13)
    if mode == "sample":
        opts.update(cross_fit=False, n_folds=1)
    if mode == "even":
        opts.update(repeats=2)
    if mode == "ten":
        opts.update(n_folds=10)
    if mode == "bound":
        opts.update(g_bounds=(0.2, 0.8))
    if mode == "stochastic":

        def density(w):
            p = np.where(np.asarray(w["S"]), 0.9, 0.01)
            return np.column_stack([1 - p, p])

        rule = Stochastic(density, name="s", density_kind="known")
    w = np.where((A == 1) & (S == 1), 0.0, 1.0)
    if mode in ("weight", "scaled"):
        kw.update(weights="w", mechanism_law="target")
        if mode == "scaled":
            w *= 100
    f = pd.DataFrame(
        dict(Y=Y, A=A, S=S, X=X, id=np.arange(n) // 4, w=w, Z=(X > 0).astype(int))
    )
    est = AdaptiveIPTW(interventions=[Static(0, name="never"), rule], **opts)
    result = est.fit(
        f,
        outcome="Y",
        treatment="A",
        covariates=["S", "X"] + (["Z"] if mode == "strata" else []),
        **kw,
    ).single()
    k, e = contrast(result)
    d = draws[0]
    data, nu, solved, _ = d
    add = addition(d)
    init = addition(d, initial=True)

    def reconstruction(owner):
        p, G, Q, L = blocks(d, owner)
        R = p * Y[:, None] - G * L
        return R.sum(axis=1) + L[np.arange(n), A]

    a = result.repeats[0].estimates[k]
    delta = reconstruction(1) - reconstruction(0)
    err = np.max(
        abs((delta - a.psi) * data.weights / np.mean(data.weights) - a.influence_curve)
    )
    print(
        mode,
        form,
        e.support.label,
        e.inference,
        e.psi,
        e.variance,
        add,
        init,
        "err",
        err,
        flush=True,
    )
    if mode in ("plain", "stochastic"):
        assert err < 1e-11
        addition(d, detail=True)
        for key in solved:
            print(
                key.spec.name,
                *[
                    np.round(np.quantile(arr, [0, 0.5, 1]), 6)
                    for arr in (
                        key.mechanism_initial,
                        key.mechanism,
                        key.regression_initial,
                        key.regression,
                    )
                ],
            )
        levels = [name for name in result.estimates if name.startswith("ey")]
        z = result.contrast(lambda v: v[1] - v[0], levels)
        print("contrast", levels, z.psi, z.variance, z.support.label, z.interval_scale)
        fresh = loads(dumps(result))
        print("saved", contrast(fresh)[1].plugin_interval)
        rr, _ = est.retarget(
            data, nu, estimands=["ey_regime", "ate_regime"], g_bounds=(0.2, 0.8)
        )
        print("retarget", rr[k].psi, addition(draws[-1]))
    if mode == "strata":
        print("sub", [(j, addition(d, mask=data.strata == j)) for j in [0, 1]])
    if mode == "even":
        print(
            "even",
            [
                (b.estimates[k].psi, b.estimates[k].variance, addition(t))
                for b, t in zip(result.repeats, draws)
            ],
        )
    return add


if __name__ == "__main__":
    for form in ("targeted", "one_step"):
        for mode in "plain stochastic even weight scaled cluster constant sample ten strata none empty cap bound".split():
            try:
                case(mode, form)
            except AssertionError:
                raise
            except Exception as e:
                print("error", mode, type(e).__name__, str(e)[:165])
    print("limit", [(v, _over_limit(v)) for v in (1.3, 1.3 * (1 + 1e-9), 1.300000002)])
    for name, V, T in [
        ("roots", [1, 1, 1], [0, 0, 99]),
        ("factor", [0, 0, 1], [1, 2, 0]),
        ("paired", [1, 4, 9], [8, 0, 0]),
    ]:
        with np.errstate(divide="ignore"):
            print(
                name,
                np.median(np.add(V, T)),
                np.median(V) + np.mean(np.sqrt(T)) ** 2,
                np.median(V) * np.median(np.sqrt(1 + np.divide(T, V))) ** 2,
            )
