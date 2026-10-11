"""F20 implementation review probes (reviewer, read-only on the worktree)."""

from __future__ import annotations

import traceback
import warnings

import numpy as np
from sklearn.linear_model import LogisticRegression

import cleverly
from cleverly.estimators import CTMLE, DRTMLE
from cleverly.estimators import TMLE
from tests.unit.test_attributable_mar_stack import _frame

assert "cleverly-tmle-beta-f20" in cleverly.__file__, cleverly.__file__
warnings.simplefilter("ignore")


def lr():
    return LogisticRegression()


def fit(estimands, *, frame=None, cls=TMLE, roles=None, **kw):
    settings = dict(
        outcome_learner=lr(),
        treatment_learner=lr(),
        missingness_learner=lr(),
        estimands=estimands,
        cross_fit=False,
        random_state=1,
    )
    settings.update(kw)
    est = cls(**settings)
    return est.fit(
        _frame() if frame is None else frame,
        outcome="Y",
        treatment="A",
        covariates=("W1", "W2"),
        delta="Delta",
        **(roles or {}),
    )


def probe(label, thunk):
    try:
        out = thunk()
        print(f"[{label}] OK -> {out}")
    except Exception as exc:  # noqa: BLE001
        print(f"[{label}] {type(exc).__name__}: {exc}")


f3 = _frame(arms=3)
probe("ctmle par", lambda: fit(("par",), cls=CTMLE))
probe("drtmle par", lambda: fit(("par",), cls=DRTMLE))
probe("drtmle guard=() par", lambda: fit(("par",), cls=DRTMLE, guard=()))
probe("strata par", lambda: fit(("par",), roles={"strata": "W2"}))
probe("bootstrap par", lambda: fit(("par",), n_bootstrap=2))
probe("cv weights par", lambda: fit(("par",), cross_fit=True, frame=_frame().assign(w=1.0 + 0 * np.arange(400)), roles={"weights": "w"}))
probe("cv id par", lambda: fit(("par",), cross_fit=True, frame=_frame().assign(c=np.arange(400) // 8), roles={"id": "c"}))
probe("cv att+par", lambda: fit(("par", "att"), cross_fit=True))
probe("cv_evaluation par", lambda: fit(("par",), cross_fit=True, cv_evaluation=True))
probe("one-step par", lambda: fit(("par",), targeting="one_step"))
probe("linear par", lambda: fit(("par",), fluctuation="linear"))

# continuous outcome
fc = _frame()
fc["Y"] = np.where(fc["Delta"] == 1, np.clip(fc["W1"] * 0.1 + 0.5, 0.01, 0.99), np.nan)
probe("continuous par", lambda: fit(("par",), frame=fc, outcome_learner=None, q_bounds=(0.0, 1.0)).single().psi("par"))
probe("continuous paf", lambda: fit(("paf",), frame=fc, q_bounds=(0.0, 1.0)))

# K=3 with reference, and the default band
r3 = fit(("ey_obs", "ey", "par", "paf"), frame=f3, reference=2.0, simultaneous=True).single()
print("K3 names", sorted(r3.estimates), "band", r3.simultaneous is not None)

# par alone (no reference arm mean requested)
ra = fit(("par",)).single()
print("par alone", sorted(ra.estimates), tuple(ra.fluctuations))
rb = fit(("par",)).single()
print("par alone deterministic", ra.psi("par") == rb.psi("par"))

# Joint vs separate for rr/or beside ey_obs
rj = fit(("ey_obs", "rr", "or", "ate")).single()
ro = fit(("rr", "or", "ate")).single()
for n in ("rr", "or", "ate"):
    print(n, rj.psi(n) == ro.psi(n), rj[n].variance == ro[n].variance)

# tipping_gamma on a joint fit with two arm means
rt = fit(("ey_obs", "ey0", "ey1", "par")).single()
probe("tipping_gamma bare 2-arm", lambda: rt.sensitivity.tipping_gamma())
probe("tipping_gamma par", lambda: rt.sensitivity.tipping_gamma("par"))
probe("tipping_gamma estimand=par", lambda: rt.sensitivity.tipping_gamma(estimand="par"))
probe("tipping_gamma ey0", lambda: rt.sensitivity.tipping_gamma("ey0"))
probe("missingness default", lambda: sorted(set(rt.sensitivity.missingness()["estimand"])))
probe("evalue default", lambda: rt.sensitivity.evalue())
probe("evalue ey_obs", lambda: rt.sensitivity.evalue("ey_obs"))
rk = fit(("ey_obs", "ey", "par"), frame=f3).single()
probe("evalue par K3", lambda: rk.sensitivity.evalue("par[0.0]"))
probe("omitted par", lambda: rt.sensitivity.omitted_confounding("par"))
probe("support", lambda: type(rt.diagnostics.support()).__name__)
probe("summary", lambda: len(str(rt.summary())))

# retarget with a missingness override / truncation sweep: both fluctuations replay
probe("truncation mech", lambda: rt.diagnostics.truncation_curve(mechanism=True).groupby("estimand")["psi"].count().to_dict())

# estimands="all" with delta: bit-identical with arm-only list?
rall = fit("all").single()
print("all names", sorted(rall.estimates), tuple(rall.fluctuations))

# PAF near zero: rare outcome
fr = _frame()
rng = np.random.default_rng(3)
fr["Y"] = np.where(fr["Delta"] == 1, (rng.random(400) < 0.01).astype(float), np.nan)
probe("rare paf", lambda: (lambda r: (r.psi("paf"), r["paf"].std_error, r.psi("ey_obs")))(fit(("ey_obs", "ey0", "paf"), frame=fr).single()))

# variable importance / refute subset with paf drop
probe("refute subset paf", lambda: type(rt.diagnostics.refute(estimand="par", tests=("subset",), n_replicates=2, random_state=1)).__name__)
