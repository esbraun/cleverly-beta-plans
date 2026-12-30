import cleverly
from pathlib import Path
print(Path(cleverly.__file__).resolve().relative_to(Path.cwd()))
from tests.unit.test_drtmle_projection import *
from tests.conftest import _first_order_curves
from cleverly.estimators import targeting as t
span=getattr(t,'span_basis',None)
def trace(h,w):
    u,b=span(h,w)
    print("max abs by column",abs(h).max(0),"rank",u.shape[1])
    return u,b
if hasattr(t,"span_basis"):
    t.span_basis=trace
with _first_order_curves():
    for g,q,gh,qh in [(law.G,Q_TIED,G_WRONG,Q_TIED),(G_TIED,law.Q,G_TIED,Q_WRONG_ARM1)]:
        l=Law(g,q)
        qh=l.q0 if g is law.G else qh
        r=fit(l.frame,estimator(gh,qh))
        f=r.fluctuations["effect_modification"]
        print("max tilt",max(abs(f.mechanism.propensity-r.nuisance.propensity.arm(1.))))
        print("initial tilt scores",f.mechanism.score_initial)
        print("max curve error",abs(curves(r)-l.curve(qh if g is law.G else l.targeted(qh,gh),gh,d_a=True,d_y=True)).max())
        print("max extra",abs(f.reduction.reduced.gr2).max())

# Diagnostic only. Supply the known zeros for these laws, without an empirical cutoff.
def oracle(h,w):
    x=h.copy()
    if case in ("Q","Q-only"): x[:]=0
    elif h.shape[1] in (6,8): x[:,2:]=0
    return span(x,w)
try:
    t.span_basis=oracle
    with _first_order_curves():
        for case,fn,args in [
            ("Q",TestTheOutcomeCorrection().test_the_point_is_exact_and_the_curve_weights_d_y,None),
            ("Q-only",TestTheGuards().test_the_q_guard_subtracts_d_a_only,(Law(law.G,Q_TIED),)),
            ("g",TestTheEstimatedMechanism().test_the_oracle_point_is_exact_and_the_interval_withheld,(Law(G_TIED,law.Q),)),
            ("multi",TestTheMultiArmPair().test_the_saturated_fit_is_exact,())]:
            try:
                if args is None:
                    l=Law(law.G,Q_TIED)
                    args=(fit(l.frame,estimator(G_WRONG,l.q0)),l)
                fn(*args)
                print(case,"oracle zeros pass")
            except Exception as e:
                print(case,type(e).__name__,str(e)[:140])
finally:
    t.span_basis=span
