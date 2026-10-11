import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.estimators import DRTMLE
from cleverly.estimators.tmle import correction_parts
from tests import discrete_law_mar_multi as law
from tests.studies.mar_arm_indexed_laws import LawOutcome, LawResponse, LawTreatment


def fit(mu=None, pi=None, g=None):
    frame = law.frame()
    est = DRTMLE(
        randomized=True,
        cross_fit=False,
        outcome_learner=LawOutcome(law.LAW, mu=mu),
        treatment_learner=LawTreatment(law.LAW, g=g),
        missingness_learner=LawResponse(law.LAW, pi=pi),
        reduced_outcome_learner=LinearRegression(),
        reduced_treatment_learner=LogisticRegression(C=1e6, max_iter=2000),
        estimands=("ey", "ate", "rr", "or"),
        simultaneous=True,
        random_state=0,
        tol=1e-10,
        max_outer=100,
    )
    return est.fit(frame, outcome="Y", treatment="A", covariates=["W"], delta="Delta").single()


for tag, kw in {
    "oracle": {},
    "outcome_drift": {"mu": law.WRONG_Q},
    "observation_drift": {"pi": law.WRONG_PI},
    "both": {"mu": law.WRONG_Q, "pi": law.WRONG_PI},
}.items():
    r = fit(**kw)
    fl = r.repeats[0].fluctuations["mean"]
    red = fl.reduction
    parts = correction_parts(r.data, r.repeats[0].nuisance, fl, fl.targeted,
                             r.repeats[0].nuisance.scaler.scale(r.data.outcome))
    print("==", tag, "rounds", red.rounds, red.exit_reason, "conv", red.converged)
    print(" score ok", r.diagnostics.score_equations().passed, "corr ok", r.diagnostics.corrections().passed)
    print(" names", list(r.estimates))
    for name in law.NAMES:
        print(f"  {name}: {r.estimates[name].psi - law.natural(name):+.3e}")
    for arm in r.data.arm_codes:
        print(f"  arm {arm}: |DA| {np.abs(parts.d_a[arm]).max():.3f} |DM| {np.abs(parts.d_m[arm]).max():.3f} |DY| {np.abs(parts.d_y[arm]).max():.3f}")
    print(" eps_Y", red.epsilon, "eps_A", fl.mechanism.epsilon, "eps_M", red.observation.epsilon)
    print(" eps_std", fl.epsilon)
    for nm in ("gamma_a", "gamma_m", "r_a", "r_m", "e"):
        print("  ", nm, np.abs(getattr(red.reduced, nm)).max() if nm in ("r_a", "r_m", "e") else "")
    if tag == "oracle":
        cells = law.cell_of_row()
        for name in law.NAMES:
            ic = np.asarray(r.estimates[name].influence_curve)
            per = np.array([ic[np.flatnonzero(cells == p)[0]] for p in range(len(law.SUPPORT))])
            print("  eif gap", name, np.abs(per - law.eif(name)).max(), "within-cell", max(np.ptp(ic[cells == p]) for p in range(len(law.SUPPORT))))
