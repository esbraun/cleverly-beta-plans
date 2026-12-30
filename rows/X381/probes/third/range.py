import sys; from tests.unit.test_score_silent_cells import *
from tests.unit.test_replicate_weights import _jk1
warnings.simplefilter("ignore")
d=frame(pattern(1200,0.,1.)); cols=pd.DataFrame(_jk1(d.psu.to_numpy()),columns=[f"r{j}" for j in range(40)])
sh=ec.score_assessment
for nm,dd,k in (("iid",d,{}),("cluster",d,dict(cluster="psu")),("jk",pd.concat([d,cols],axis=1),dict(weights="wt",replicates=ReplicateDesign(tuple(cols),"JK1")))):
    for sc in SCALES:
        h=[]; ec.score_assessment=lambda *a,**q:h.append((a,q)) or sh(*a,**q); assess(dd,sc,**k); ec.score_assessment=sh
        (f,D,s),q=h[0]
        for u in (1e-30,1e-29,1e-20,1e20,9e29):
            try:
                a=sh(f,D,{"S":u*s["S"]},**q); a0=sh(f,D,s,**q); e,e0=a["calibration[S]"],a0["calibration[S]"]
                print(u,nm,sc,"rel move %.0e %.0e"%(abs(e.psi*u/e0.psi-1),abs(e.std_error*u/e0.std_error-1)),e.inference==e0.inference,e.reference_df,e0.reference_df,"%.3g"%a["risk_difference"].std_error,a["risk_difference"].reference_df)
            except Exception as x: print(u,nm,sc,type(x).__name__,str(x)[:90])
