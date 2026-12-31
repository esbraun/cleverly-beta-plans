"""Differentiate the two prediction and credit choices in fitted records."""

import numpy as np
import pandas as pd
import trial as t
from cleverly.interventions import Stochastic
from reproduce import AdaptiveIPTW, contrast, laws
from trial import addition, blocks, draws


def law(i, form):
    r = np.random.default_rng([39633, i])
    n = 1800
    S = r.binomial(1, 0.12, n)
    X = r.uniform(-1, 1, n)
    g = 0.12 + 0.06 * X
    A = r.binomial(1, g)
    Y = r.binomial(1, np.where(S, 0.03 + 0.3 * (X > 0.6), 0.22))

    def pol(v, name):
        def p(w):
            u = np.where(np.asarray(w["S"]), v, 0.15)
            return np.column_stack([1 - u, u])

        return Stochastic(p, name=name, density_kind="known")

    draws.clear()
    f = (
        AdaptiveIPTW(
            reduced_outcome_learner=laws.DesignBasisGLM(1),
            form=form,
            n_folds=5,
            cross_fit=True,
            random_state=i,
            simultaneous=False,
            interventions=[pol(0.1, "l"), pol(0.9, "h")],
        )
        .fit(
            pd.DataFrame(dict(Y=Y, A=A, X=X, S=S)),
            treatment="A",
            outcome="Y",
            covariates=["S", "X"],
            treatment_probabilities=np.column_stack([1 - g, g]),
        )
        .single()
    )
    e = contrast(f)[1]
    draw = draws[0]
    p, G, Q, L = blocks(draw, 1)
    u, H, R, M = blocks(draw, 0)

    def bundle(p, G, L):
        return L[np.arange(n), A] + (p * Y[:, None] - G * L).sum(axis=1)

    err = np.max(abs(e.influence_curve - (bundle(p, G, L) - bundle(u, H, M) - e.psi)))
    assert err < 1e-11
    full = addition(draw)
    assert abs(full - addition(draw, one=0, zero=1)) < 1e-14
    try:
        t._cuts = lambda w, m, y, p, a: _reach_fn(w, m, y, a)
        nop = addition(draw)
        t._cuts = cuts

        def last(d, owner, initial=False):
            p, G, Q, L = blocks(d, owner, initial)
            _, g, _, l = blocks(d, owner, False)
            q = p * Y[:, None] - g * l
            for key in d[2]:
                if key.spec.owner == owner:
                    j = np.argmax(key.spec.arm_weights[0])
                    q[:, j] = key.regression
            return p, G, q, L

        t.blocks = last
        final = addition(draw)
        t.blocks = blocks
        other = addition(draw, initial=True)
    finally:
        t._cuts = cuts
        t.blocks = blocks
    return np.array([e.psi, e.variance, full, nop, final, other, err])


cuts = t._cuts
_reach_fn = t._reach
for form in ("targeted", "one_step"):
    z = np.array([law(i, form) for i in range(20)])
    print(form, "max error", max(z[:, 6]))
    for j in (3, 4, 5):
        gap = abs(z[:, 2] - z[:, j])
        i = gap.argmax()
        print(j, sum(gap > 1e-13), i, z[i].tolist())
