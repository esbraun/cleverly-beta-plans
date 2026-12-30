import sys; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import cand, proto, one, numpy as np
cand.ACTIVE={"main":cand.MODES["main"],"none":cand.MODES["none"]}
for fl in (1e-6,1e-7,1e-8,1e-9,1e-10,1e-12):
    cand.ACTIVE[f"f{fl:g}"]=((lambda f:(lambda V,P,T:proto.transport(V,P,T,cap=.04,floor=f)))(fl),0)
import trans; cand.ACTIVE["Told"]=cand.MODES["T0.04"]
F="ltmle_cross_fitted_estimated_identity"
for t in [(F,"k2_l2_none_survival","unequal40",11,x) for x in (5193,598,4485)]+[(F,"k2_l3_none_survival","unequal40",20,x) for x in (1755,3532)]:
    r,o=one.fit(*t); print(t[1:],{k:(np.round(m["se"][[0,1,2,5]],5).tolist(),np.round(m["lost"][5],4)) for k,m in o[0]["modes"].items() if k!="main"})
