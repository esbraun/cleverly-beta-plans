import sys; sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'.']
import cand, numpy as np, time
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as designs, few_cluster_longitudinal_msm as msm
def fit(cfg,name,sizes,J,draw):
    d=law.DESIGNS_BY_NAME[name]; seed=designs.draw_seed(name,sizes,J,draw,"property",msm.SEED)
    fr=law.draw(d,J,sizes,seed,latent="scaled"); cand.OUT.clear()
    r=msm.fit_draw(cfg,d,J,fr); return r, list(cand.OUT)
if __name__=="__main__":
    F="ltmle_cross_fitted_estimated_identity"
    todo=[(F,"k2_l2_none_survival","unequal40",11,x) for x in (5193,598,4485,0)]+[(F,"k2_l3_none_survival","unequal40",20,x) for x in (1755,3532)]+[("ltmle_cross_fitted_known_logit","k2_l3_censored_end","unequal40",9,98),("ltmle_cross_fitted_estimated_logit","k2_l3_none_end","unequal40",7,15)]
    for t in todo:
        a=time.time(); r,o=fit(*t); print(t,"calls",len(o),round(time.time()-a,1))
        for s in o[0]["stats"]: print("   ",{k:float(f"{v:.3g}") for k,v in s.items()})
        for k,m in o[0]["modes"].items(): print("  %-14s"%k,"se",np.array2string(m["se"],precision=3,suppress_small=True),"df",np.array2string(m["df"],precision=1),"lost",np.array2string(m["lost"],precision=3,suppress_small=True))
