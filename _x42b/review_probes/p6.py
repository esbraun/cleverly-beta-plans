import sys, time; sys.path.insert(0, sys.argv[1])
from law import *
from cleverly.interventions import ModifiedPolicy, Piece
from cleverly.longitudinal import DynamicRegimen
def up(factor, t):
    col=f"L{t}"
    knee=lambda h: np.asarray(P.upper(np.asarray(h[col],dtype=float))/factor, dtype=float)
    sc=(lambda a,h: factor*np.asarray(a,dtype=float), lambda b,h: np.asarray(b,dtype=float)/factor, lambda b,h: np.full_like(np.asarray(b,dtype=float),1/factor))
    return ModifiedPolicy(f"up{factor} at {t}", pieces=(Piece(-np.inf, knee, *sc), Piece(knee, np.inf)), policy_kind="known")
plans = {"natural_prices": P.regimens(("natural_prices",),3)["natural_prices"]}
for fct in (1.06,1.12,1.25):
    plans[f"up{fct}"]=DynamicRegimen(f"up{fct}", tuple(up(fct,t) for t in range(1,4)))
f=sample_c(10000,1000)
t0=time.time()
r=CausalStudy(f, design=design()).identify(RegimeContrast(plans, reference="natural_prices")).estimate(method=method())
print(time.time()-t0)
print(r.to_frame()[["estimand","psi","ci_lower","ci_upper"]].round(4).to_string())
s=r.diagnostics.support().to_frame(); print(s[s.time==3][["regimen","n_followed","max_weight","effective_n"]].round(2).to_string())
f0=sample_c(10000,1000,cens=False)
for fct in (1.06,1.12,1.25):
    a=f0["A3"].to_numpy(); l=f0["L3"].to_numpy(); print(fct, "cap binds at node 3", np.mean(a>=P.upper(l)/fct).round(3))
