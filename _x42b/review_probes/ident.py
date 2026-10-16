import sys, os; sys.path.insert(0, "/home/claude/cleverly-beta-plans/_x42b")
from law import *
f = sample_c(2000, 1000, cens=False)
plans = P.regimens(P.LABELS, TAU)
st=CausalStudy(f, design=design(cens=False))
eff = st.identify(RegimeContrast(plans, reference="natural_prices"))
print(eff.summary())
print([m for m in dir(st) if "hist" in m], [m for m in dir(st.design) if "hist" in m])
# rise without hold: does a plain 1.12 scaling get refused?
from cleverly.interventions import ModifiedPolicy, Piece
from cleverly.longitudinal import DynamicRegimen
def raw(t):
    return ModifiedPolicy(f"raw at {t}", pieces=(Piece(-np.inf, np.inf, lambda a,h: 1.12*np.asarray(a,float), lambda b,h: np.asarray(b,float)/1.12, lambda b,h: np.full_like(np.asarray(b,float),1/1.12)),), policy_kind="known")
try:
    r=st.identify(RegimeContrast({"natural_prices":plans["natural_prices"], "raw":DynamicRegimen("raw", tuple(raw(t) for t in (1,2,3)))}, reference="natural_prices")).estimate(method=method(cens=False))
    print("RAW RAN", r.to_frame())
except Exception as e: print("RAW REFUSED", type(e).__name__, str(e)[:400])
try:
    r=st.identify(RegimeContrast({"natural_prices":plans["natural_prices"], "fixed8":(8.0,8.0,8.0)}, reference="natural_prices"))
    print("FIXED identify ok")
    r.estimate(method=method(cens=False))
except Exception as e: print("FIXED REFUSED", type(e).__name__, str(e)[:400])
