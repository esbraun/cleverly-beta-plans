import sys; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import cand, trans, one, numpy as np
cand.ACTIVE={k:cand.MODES[k] for k in ["main","none","lev.01","floor1","T0","T0.01","T0.04","T0.1","T0.25","T0f","T0.04f","T0.1f"]}
F="ltmle_cross_fitted_estimated_identity"
todo=[(F,"k2_l2_none_survival","unequal40",11,x) for x in (5193,598,4485,0)]+[(F,"k2_l3_none_survival","unequal40",20,x) for x in (1755,3532)]
for t in todo:
    r,o=one.fit(*t); print(t[1:],"df",np.round(next(iter(o[0]["modes"].values()))["df"],1))
    for k,m in o[0]["modes"].items(): print("  %-7s"%k,np.array2string(m["se"],precision=3,suppress_small=True),"lost",np.array2string(m["lost"],precision=3,suppress_small=True))
