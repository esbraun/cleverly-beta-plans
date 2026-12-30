"""Compare ord_base.* with ord_new.* in the folder argv[1]."""
import pickle,glob,numpy as np,sys
from collections import Counter,defaultdict
L=lambda t:{k:v for f in glob.glob(f"{sys.argv[1]}/ord_{t}.[0-9]") for k,v in pickle.load(open(f,"rb")).items()}
A,B=L("base"),L("new")
g=defaultdict(list)
for k in A:g[k[:2]].append(k)
for key,ks in g.items():
    c=Counter();dp=[];ds=[];notes=[]
    for k in ks:
        a,b=A[k],B[k]
        if isinstance(a,str) or isinstance(b,str):
            t=("err" if isinstance(a,str) else "ok")+"->"+("err" if isinstance(b,str) else "ok"); c[t]+=1
            if t!="err->err": notes.append((k,t,a if isinstance(a,str) else b))
            continue
        c["ok->ok"]+=1
        if a["span"]["reduced"]!=b["span"]["reduced"]: c["retry differs"]+=1; notes.append((k,a["span"]["reduced"],b["span"]["reduced"],a["status"],b["status"]))
        if a["span"]["rank"]!=b["span"]["rank"]: c["rank differs"]+=1
        c["retry base"]+=a["span"]["reduced"]>0
        m=0
        for x,y in zip(a["rows"],b["rows"]):
            if x[4:]!=y[4:]: c["label/inference differs"]+=1; notes.append((k,x[1],x[4:],y[4:]))
            m=max(m,abs(x[2]-y[2])/x[3],abs(x[3]-y[3])/x[3])
        dp.append(m)
    q=np.quantile(dp,[.5,.99,1]) if dp else None
    print(key,dict(c),"max shift in SE, median/.99/max",q, "n>1e-6:",int(np.sum(np.array(dp)>1e-6)))
    for n in notes[:8]: print("    ",n)
