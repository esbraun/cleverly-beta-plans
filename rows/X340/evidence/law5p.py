"""probe.py's reading on the laws and fits of cumulative-bound-rate, horizon 5.  python law5p.py OUT LAW ARM N REPS FOLDS"""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
sys.path.insert(0,"/home/user/cleverly-tmle")
import numpy as np,pandas as pd
from tests.studies import cumulative_bound_rate as S,_cumulative_bound_rate_law as L
src=open("/home/user/cleverly-beta-plans/rows/X340/evidence/probe.py").read(); ns={}; exec("import numpy as np\ndef raw"+src.split("def raw")[1].split("def one")[0],ns); raw=ns["raw"]
out,lw,arm,n,reps,folds=sys.argv[1:]; n,reps,folds=int(n),int(reps),int(folds); T=L.truths(); o=[]
for s in range(reps):
    d=L.draw(lw,n,9_000_000+s); f=S.fit("ltmle",d,arm,folds,s); r=S.fit("ltmle",d,"ref",folds,s)
    k={x.regimen.label:x for x in f.repeats[0].fits.values() if x.horizon==5}; cur={l:x.influence_curve_scaled for l,x in k.items()}; ad={l:raw(x) for l,x in k.items()}
    for name,c,a,sh in ((L.NEVER,cur["never"],ad["never"][0],ad["never"][1]),(L.CONTRAST,cur["always"]-cur["never"],ad["always"][0]-ad["never"][0],max(x[1] for x in ad.values()))):
        e,z=f.estimates[name],r.estimates[name]; o.append(dict(s=s,k=name[:5],psi=e.psi,se=e.plugin_std_error,lo=e.plugin_interval[0],hi=e.plugin_interval[1],st=e.inference,share=sh,ser=(c+a).std(ddof=1)/n**.5,B=a.mean(),psi0=z.psi,se0=z.plugin_std_error,lo0=z.plugin_interval[0],hi0=z.plugin_interval[1],t=T[name]))
D=pd.DataFrame(o); D["cfg"]=" ".join(sys.argv[2:]); D.to_parquet(out)
