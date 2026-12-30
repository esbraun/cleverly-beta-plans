import sys,glob; sys.path[:0]=['/tmp/x380','.']
import numpy as np; from read import load,T,msm
G={}
for f in sorted(glob.glob('/tmp/x380/cf*.pkl')): G.setdefault(f.rsplit("_",1)[0],[]).append(f)
for k,v in G.items():
    ok=[]
    for f in v: ok+=load(f)[0]
    df=np.array([r[2] for r in ok]);ddf=np.array([r[4] for r in ok]);A={m:np.array([r[3][m] for r in ok]) for m in("main","none","P.04","P.01")};L={m:np.array([r[5][m] for r in ok]) for m in("main","P.04","P.01")}
    sh=np.isfinite(df)&(ddf>=2)&(L["main"]<=.01); w=sh&(L["P.04"]>.01)
    if not w.any(): continue
    r=A["main"]/np.median(A["main"],0)
    print(k.split('/')[-1],"withheld",w.sum(),"per coef %",(100*w.sum(0)/sh.sum(0)).round(1),"main se/median of withheld q",np.quantile(r[w],[.1,.5,.9]).round(2),"share over 2x",(r[w]>2).mean().round(2),"lost q",np.quantile(L["P.04"][w],[.1,.5,.9]).round(3),"new/main q",np.quantile((A["P.04"]/A["main"])[w],[.1,.5,.9]).round(2))
