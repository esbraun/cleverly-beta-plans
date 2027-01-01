import sys
import pandas as pd
import numpy as np
for path in sys.argv[1:]:
    d=pd.read_csv(path)
    d["fail"]=~(d.s<=1e-10)
    d["err"]=d.b-d.truth
    print(path,"exceptions",d.b.isna().sum())
    print(d.groupby("method")[["fail","cpu","extra"]].sum())
    print("name R rmseB C seErrorB C failB C new over20B C flag worstJ lossB C hitsB C")
    for name,t in d.groupby("name",sort=False):
        b,c=[t[t.method==f].set_index("j") for f in "BC"]
        assert b.index.equals(c.index)
        assert len(b)==(128 if min(b.index)>100 else 32)
        rms=[(x.err.pow(2).mean())**.5 for x in (b,c)]
        known=name in "pd wt cl st p".split() or name.endswith("-d")
        se=[abs(x.se.mean()/x.b.std()-1) for x in (b,c)] if known else [0,0]
        flag=rms[1]>1.10*rms[0] or se[1]-se[0]>.10
        j=(c.err**2-b.err**2).idxmax()
        print(name,len(b),*np.round(rms+se,5),b.fail.sum(),c.fail.sum(),
              (~b.fail&c.fail).sum(),(b.r>20).sum(),(c.r>20).sum(),
              "*" if flag else "-",j,round(b.err[j]**2,5),round(c.err[j]**2,5),
              b.hits[j],c.hits[j])
