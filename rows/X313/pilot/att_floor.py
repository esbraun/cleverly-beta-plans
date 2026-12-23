import sys; sys.path.insert(0,'/home/user/cleverly-beta-plans/rows/X313/pilot'); import numpy as np, read as r
from scipy.special import stdtrit
for law in ("site24","siteu","site"):
    g,_=r.load(f"/tmp/x313[fn]/fresh-{law}-*"); rows=g[f"fresh-{law}","att"]
    z=[r.rules(x) for x in rows]; E=np.array([x["err"] for x in rows]); c=np.array([a[1]["c"] for a in z]); v=np.array([a[0]["R+min"][0] for a in z]); d=np.array([a[0]["R+min"][1] for a in z]); b=np.array([a[0]["base"][0] for a in z])
    for lo,hi in ((0,1.3),(1.3,2),(0,2),(2,3),(3,99)):
        m=(c>=lo)&(c<hi); e=E[m]; se=np.sqrt(v[m]); q=stdtrit(np.maximum(d[m],1),.975)
        print(law,(lo,hi),m.sum(),"bias %.4f sd %.4f rmsSE/sd %.3f base/sd %.3f cov %.3f miss lo/hi %.3f %.3f centred cov %.3f med df %.1f"%(e.mean(),e.std(),np.sqrt((se**2).mean())/e.std(),np.sqrt(b[m].mean())/e.std(),np.mean(abs(e)<=q*se),np.mean(e<-q*se),np.mean(e>q*se),np.mean(abs(e-e.mean())<=q*se),np.median(d[m])))
