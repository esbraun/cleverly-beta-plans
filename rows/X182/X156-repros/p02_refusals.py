"""X156 p02: refusals and warnings (C4). For each case: available_methods' tmle row, planned_fits,
estimate, and the learner fits made before the outcome (counted by a LogisticRegression subclass).
A refusal should come before any learner fit, and planned_fits should raise the same refusal.

Run: python -I p02_refusals.py
"""

import sys, os, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
import _law as L
from cleverly import CausalStudy, PointTreatment, ModifiedTreatmentPolicy as MTP, ModifiedTreatmentPolicyEffect as MTPE
from cleverly.interventions import (Shift, Scale, Piecewise, ModifiedPolicy, Piece, DoseQuantile,
                                    FittedPolicy, Support, Randomizer)

FITS = [0]


class Counting(LogisticRegression):
    def fit(self, X, y, sample_weight=None):
        FITS[0] += 1
        return super().fit(X, y, sample_weight=sample_weight)


def kw():
    return dict(outcome_learner=Counting(C=1e6, max_iter=2000), treatment_learner=Counting(C=1e6, max_iter=2000), random_state=1)


f = L.draw(1500, 3)
dose = CausalStudy(f, design=L.design())


def short(e):
    return f"{type(e).__name__}: {str(e).splitlines()[0][:230]}"


def case(label, study, estimand, extra=None, build=None):
    extra = extra or {}
    print(f"== {label}")
    if build is not None:
        try:
            estimand = build()
        except Exception as e:
            print("   build:", short(e)); return
    try:
        rows = study.identify(estimand).available_methods()
        tm = [m for m in rows if m.name == "tmle"][0]
        print("   available tmle:", tm.available, "" if tm.refusal is None else str(tm.refusal)[:150])
    except Exception as e:
        print("   available:", short(e))
    try:
        print("   plan:", study.planned_fits(estimand, **kw(), **extra).total_fits)
    except Exception as e:
        print("   plan:", short(e))
    FITS[0] = 0
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        try:
            r = study.estimate(estimand, **kw(), **extra)
            fr = r.to_frame()
            print(f"   estimate: ok, {len(fr)} rows {list(fr.estimand)[:4] if len(fr) else []}; fits={FITS[0]}")
            try:
                r.summary()
            except Exception as e:
                print("   summary:", short(e))
        except Exception as e:
            print(f"   estimate: {short(e)}; fits before refusal={FITS[0]}")
    names = sorted({f"{x.category.__name__}: {str(x.message)[:140]}" for x in w if "Positivity" in x.category.__name__ or "DataWarning" in x.category.__name__ or "Tuning" in x.category.__name__})
    for nme in names:
        print("   warn:", nme)


case("C01 Effect with one policy", dose, None, build=lambda: MTPE([Shift(0.5, cap=None)]))
case("C02 Effect with one policy and reference", dose, None, build=lambda: MTPE([Shift(0.5, cap=None)], reference="+0.5"))
case("C03 Effect reference not a policy name", dose, None, build=lambda: MTPE([Shift(0.0, cap=None), Shift(0.5, cap=None)], reference="nope"))
case("C04 two Shifts with equal delta, different caps (default names)", dose, None, build=lambda: MTP([Shift(0.5, cap=None), Shift(0.5, cap=1.5)]))
case("C05 Shift on a binary treatment", CausalStudy(f.assign(A=(f.A > 0).astype(int)), design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"])), MTP([Shift(0.5, cap=None)]))
case("C06 Shift(1) on 0/1 binary treatment (maps levels to levels where capped)", CausalStudy(f.assign(A=(f.A > 0).astype(int)), design=PointTreatment(outcome="Y", treatment="A", adjustment=["W1", "W2"])), MTP([Shift(1.0, cap=1.0)]))
bad_inv = ModifiedPolicy("bad inverse", pieces=(Piece(-np.inf, np.inf, lambda a, h: a + 0.5, lambda b, h: b - 0.4, lambda b, h: 1.0),), policy_kind="known")
case("C07 ModifiedPolicy with a wrong inverse", dose, MTP([bad_inv]))
bad_der = ModifiedPolicy("bad derivative", pieces=(Piece(-np.inf, np.inf, lambda a, h: 2 * a, lambda b, h: b / 2, lambda b, h: 2.0),), policy_kind="known")
case("C08 ModifiedPolicy with a wrong derivative", dose, MTP([bad_der]))
gap = ModifiedPolicy("gap", pieces=(Piece(-np.inf, 0.0, lambda a, h: a + 0.5, lambda b, h: b - 0.5, lambda b, h: 1.0), Piece(0.5, np.inf)), policy_kind="known")
case("C09 ModifiedPolicy pieces leave a gap", dose, MTP([gap]))
nonmono = ModifiedPolicy("non-monotone", pieces=(Piece(-np.inf, np.inf, lambda a, h: a ** 2, lambda b, h: np.sqrt(b), lambda b, h: 0.5 / np.sqrt(b)),), policy_kind="known")
case("C10 ModifiedPolicy non-monotone map", dose, MTP([nonmono]))
case("C11 randomizer that is not a Randomizer", dose, None, build=lambda: MTP([ModifiedPolicy("r", pieces={"a": (Piece(-np.inf, np.inf),)}, randomizer=lambda n: np.zeros(n), policy_kind="known")]))
case("C12 ModifiedPolicy without policy_kind", dose, None, build=lambda: MTP([ModifiedPolicy("nk", pieces=(Piece(-np.inf, np.inf),))]))
case("C13 tuned cap without target", dose, MTP([Shift(0.5, cap=DoseQuantile(0.9))]))
case("C14 FittedPolicy target population", dose, None, build=lambda: MTP([FittedPolicy("fp", fit=lambda fr: Shift(0.5, cap=None), target="population")]))
case("C15 ratio=classifier with density_bins", dose, MTP([Shift(0.5, cap=None)]), {"ratio": "classifier", "density_bins": 20})
case("C16 cap above max observed dose", dose, MTP([Shift(0.5, cap=float(f.A.max()) + 1.0)]))
sup = CausalStudy(f.assign(A=f.A.clip(lower=-1.0)), design=L.design(treatment_support=Support(-0.5, np.inf)))
case("C17 observed dose below declared support", sup, MTP([Shift(0.5, cap=None)]))
sup2 = CausalStudy(f, design=L.design(treatment_support=Support(-np.inf, 2.0)))
case("C18 policy assigns a dose above declared support (observed inside)", CausalStudy(f[f.A < 2.0].reset_index(drop=True), design=L.design(treatment_support=Support(-np.inf, 2.0))), MTP([Shift(0.5, cap=None)]))
iso = f.copy(); iso.loc[:4, "A"] = 15.0 + np.arange(5) * 0.01
case("C19 isolated dose cluster (classifier route)", CausalStudy(iso, design=L.design()), MTP([Shift(0.5, cap=None)]))
case("C20 Shift(0) only on Effect -> reference natural course", dose, MTPE([Shift(0.0, cap=None), Shift(0.5, cap=None)]))
case("C21 negative cap Scale factor 0", dose, None, build=lambda: MTP([Scale(0.0, cap=None)]))
case("C22 Shift with NaN delta", dose, None, build=lambda: MTP([Shift(float("nan"), cap=None)]))
case("C23 empty policies", dose, None, build=lambda: MTP([]))
case("C24 Piecewise overlapping intervals", dose, None, build=lambda: MTP([Piecewise(((-np.inf, 1.0, Shift(0.5, cap=None)), (0.0, np.inf, Shift(0.2, cap=None))))]))
case("C25 missing treatment value", None, None, build=lambda: CausalStudy(f.assign(A=f.A.where(f.index != 3)), design=L.design()))
