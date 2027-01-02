"""Coverage of the build on the four plans of parity.py, influence curve and jackknife. python build.py <seed> <samples>"""
import sys; sys.path.insert(0,"/home/user/rev444")
from parity import *
seed,n=map(int,sys.argv[1:])
for name,(arms,rule,pa,qb) in cases.items():
    tr=truth(pa,qb)
    for cv in (None,"jackknife"):
        out=[]
        for i in range(n):
            d=draw(np.random.default_rng([0x4442,seed,i]),arms)
            e=LTMLE({"p":DynamicRegimen("p",rule)},**base,**({"cluster_variance":cv} if cv else {})).fit(d,**roles).estimates["ey_regimen[p]"]
            lo,hi=e.plugin_interval; out.append((e.psi,(hi-lo)/2/T.ppf(.975,e.reference_df),e.reference_df,lo<=tr<=hi))
        o=np.array(out,float); print(name,cv or "curve","|n",n,"SD %.4f SE %.4f df %.1f covered %d"%(o[:,0].std(ddof=1),o[:,1].mean(),np.median(o[:,2]),o[:,3].sum()),flush=True)
