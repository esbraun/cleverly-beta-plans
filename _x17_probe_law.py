import warnings

import numpy as np

warnings.simplefilter("ignore")
from cleverly.estimators import CTMLE  # noqa: E402
from tests import discrete_law_oat as law  # noqa: E402

frame = law.frame()
w = frame["W"].to_numpy().astype(int)
a = frame["A"].to_numpy()
y = frame["Y"].to_numpy()


def fit(design, shift=0.0, **kw):
    return (
        CTMLE(
            strategy="oat",
            oat_design=design,
            outcome_learner=law.OracleOutcome(shift=shift),
            treatment_learner=law.SaturatedCategorical(),
            cross_fit=False,
            simultaneous=False,
            estimands=("ey", "ate"),
            random_state=0,
            **kw,
        )
        .fit(frame, outcome="Y", treatment="A")
        .single()
    )


per = fit("per_arm")
shared = fit("shared")
g_per = per.nuisance.propensity.values
g_sh = shared.nuisance.propensity.values
print("per col0 rows w0", np.unique(g_per[w == 0, 0]), "w1", np.unique(g_per[w == 1, 0]))
print("projection arm0", law.projection(0), "arm1", law.projection(1))
print("shared col0 w0", np.unique(g_sh[w == 0, 0]), "w1", np.unique(g_sh[w == 1, 0]))
print("max diff", np.max(np.abs(g_per - g_sh)))
print({k: (e.psi, law.TRUTH) for k, e in per.estimates.items()})
print({k: e.psi for k, e in shared.estimates.items()})
ps = fit("per_arm", shift=0.05)
ss = fit("shared", shift=0.05)
print("shift", {k: ps.estimates[k].psi - ss.estimates[k].psi for k in ps.estimates})
# crux
proj = np.column_stack([law.projection(0), law.projection(1)])
for arm, name in ((0, "ey[0]"), (1, "ey[1]")):
    g = proj[w, arm]
    q = law.Q[w, arm]
    d = (a == arm) / g * (y - q) + q - law.TRUTH[arm]
    ic = np.asarray(per.estimates[name].influence_curve)
    print(name, "max |IC - D(G0|Q0)|", np.max(np.abs(ic - d)))
    g0 = np.column_stack([1 - law.G1, law.G1])[w, arm]
    eif = (a == arm) / g0 * (y - q) + q - law.TRUTH[arm]
    print(name, "max |IC - EIF| on tied rows", np.max(np.abs(ic - eif)[w <= 1]))
print(per.estimates["ey[0]"].influence_curve[:3])
print("shift psis", {k: (ps.estimates[k].psi, ss.estimates[k].psi) for k in ps.estimates})
for sh in (0.05, -0.1):
    for d in ("per_arm","shared"):
        r = fit(d, shift=sh)
        print(sh, d, {k: e.psi for k, e in r.estimates.items()}, {g: f.epsilon for g, f in r.fluctuations.items()})
