import sys,pandas as pd,numpy as np
d=pd.concat([pd.read_csv(f) for f in sys.argv[1:]])
print(f"{'cfg':42} draws reg/se hat/se U | today ext | lab  covL covOut missL(all) || vs0 today ext lab covL missL || vs1 today ext lab covL missL")
for c,g in d.groupby("cfg",sort=False):
    V=int(c.split(":")[6]); L=(g.U<=.35)&(g.hat<=.8*g.se)&(V>=5); o=f"{c:42} {len(g):6d} {(g.regret/g.se).mean():.2f} {(g.hat/g.se).mean():.2f} {g.U.mean():.2f} | {g.today.mean():.3f} {g.ext.mean():.3f} | {L.mean():.3f} {g.ext[L].mean():.3f} {g.ext[~L].mean():.3f} {(L&(g.ext==0)).mean():.4f} "
    for j in (1,2):
        h=g.dropna(subset=[f"ext{j}"]); K=(h.U<=.35)&(h.hat<=.8*h[f"sd{j}"])&(V>=5)
        o+=f"|| {h[f'today{j}'].mean():.3f} {h[f'ext{j}'].mean():.3f} {K.sum()/len(g):.3f} {h[f'ext{j}'][K].mean():.3f} {(K&(h[f'ext{j}']==0)).sum()/len(g):.4f} "
    print(o)
