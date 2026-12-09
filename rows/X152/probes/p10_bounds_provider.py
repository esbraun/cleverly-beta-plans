"""utils/bounds.py promises (exact), ExplicitAdjustmentProvider and TrialATE outside a trial design."""
import warnings, numpy as np
from sklearn.linear_model import LogisticRegression
import cleverly
from cleverly import CausalStudy, PointTreatment, ATE, ATT, TrialATE, ExplicitAdjustmentProvider
from cleverly.utils.bounds import (resolve_g_bounds, shrink_probabilities, auto_g_bounds_saturated,
    resolve_cumulative_g_bounds, g_bounds_for)
from _law import *
warnings.simplefilter("ignore")
def chk(tag, ok): print(("PASS " if ok else "FAIL ") + tag)
def raises(tag, f):
    try: f(); print("FAIL (no raise) " + tag)
    except Exception as e: print(f"PASS {tag}: {type(e).__name__}: {str(e)[:110]}")
for n in (100, 1000, 1e5):
    lo, hi = resolve_g_bounds("auto", n)
    chk(f"auto at n={n:g}: {lo:.6f} = 5/(sqrt n log n)", abs(lo - 5/(np.sqrt(n)*np.log(n))) < 1e-15 and abs(hi - (1-lo)) < 1e-15)
chk("auto ATT pair 0.025", resolve_g_bounds("auto", 1000, for_att=True) == (0.025, 0.975))
chk("auto capped below 0.5 at n=10", resolve_g_bounds("auto", 10)[0] < 0.5)
chk("saturated at 10, not at 100", auto_g_bounds_saturated(10) and not auto_g_bounds_saturated(100))
chk("scalar 0.05", resolve_g_bounds(0.05, 1000) == (0.05, 0.95))
chk("pair", resolve_g_bounds((0.01, 0.9), 1000) == (0.01, 0.9))
raises("auto n<3", lambda: resolve_g_bounds("auto", 2))
raises("scalar 0.6", lambda: resolve_g_bounds(0.6, 1000))
raises("bool True", lambda: resolve_g_bounds(True, 1000))
raises("pair reversed", lambda: resolve_g_bounds((0.9, 0.1), 1000))
raises("string 'tight'", lambda: resolve_g_bounds("tight", 1000))
raises("pair with nan", lambda: resolve_g_bounds((np.nan, 0.9), 1000))
p = np.array([0.0, 1e-5, 0.5, 1.0])
chk("shrink [0.0005, 0.9995]", np.allclose(shrink_probabilities(p, 0.9995), [0.0005, 0.0005, 0.5, 0.9995]))
raises("shrink alpha 1.0", lambda: shrink_probabilities(p, 1.0))
raises("cumulative auto refuses", lambda: resolve_cumulative_g_bounds("auto"))
chk("g_bounds_for att/atc use conditional pair", g_bounds_for("att", (0.01, 0.99), (0.025, 0.975)) == (0.025, 0.975) and g_bounds_for("mean", (0.01, 0.99), (0.025, 0.975)) == (0.01, 0.99))
# the fit applies the effective-n auto bound with weights (TR: reported in the summary)
df = draw(2000, 3); df["wt"] = np.where(df.w0 > 1.0, 6.0, 1.0)
LR = LogisticRegression(max_iter=500)
st = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV, weights="wt"))
r = st.identify(ATE()).estimate(outcome_learner=LR, treatment_learner=LR, cross_fit=False, random_state=1)
w = df.wt.to_numpy(); kish = w.sum()**2/(w**2).sum()
txt = str(r.summary(detail="full"))
want = 5/(np.sqrt(kish)*np.log(kish))
print(f"   Kish n={kish:.1f} auto lower={want:.5f}; summary mentions it: {f'{want:.4f}' in txt or f'{want:.3f}' in txt}")
# provider
r1 = CausalStudy(df.drop(columns="wt"), design=PointTreatment(outcome="Y", treatment="A", adjustment=COV)).identify(ATE()).estimate(outcome_learner=LR, treatment_learner=LR, cross_fit=False, random_state=1)
e2 = CausalStudy(df.drop(columns="wt"), design=PointTreatment(outcome="Y", treatment="A", adjustment=COV)).identify(ATE(), provider=ExplicitAdjustmentProvider(name="mine"))
r2 = e2.estimate(outcome_learner=LR, treatment_learner=LR, cross_fit=False, random_state=1)
chk("explicit provider = default provider (psi, se)", r1.to_frame().psi.iloc[0] == r2.to_frame().psi.iloc[0] and r1.to_frame().std_err.iloc[0] == r2.to_frame().std_err.iloc[0])
print("   provider recorded:", getattr(e2, "provider", None))
raises("TrialATE on PointTreatment", lambda: CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A", adjustment=COV)).identify(TrialATE(population="trial")))
raises("TrialATE population invalid", lambda: TrialATE(population="all"))
raises("TrialATE population missing", lambda: TrialATE())
