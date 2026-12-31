import pandas as pd,numpy as np
s=open("panel.py").read().split("pat=r")[0]; exec(s.split('if __name__')[0])
p=pd.read_csv("panel.csv"); V={}
for d,j in p[["d","j"]].drop_duplicates().itertuples(index=False):
    D=L.DESIGNS_BY_NAME[d]
    for i in range(8):
        f=L.draw(D,j,"equal40",960000+i)
        for r in L.regimens(D):
            if r.kind=="static": V.setdefault((d,j,r.name),[]).append(counts(f,D,r,j))
V={k:np.array(v) for k,v in V.items()}
p["h"]=[np.median(np.minimum(V[x.d,x.j,x.r][:,0],V[x.d,x.j,x.b][:,0])) for x in p.itertuples()]
p["r2"]=[np.median(np.maximum(V[x.d,x.j,x.r][:,1],V[x.d,x.j,x.b][:,1])) for x in p.itertuples()]
p.to_csv("panel2.csv",index=False); bad=p["cov"]<.9; good=p["cov"]>=.94
# 'reach' in panel is computed with each mean's own SE already
for k in("ey","ate"):
    for h in (10,12,15,20):
        z=(p.h<h)|(p.r2>1); w=p.k==k
        print(k,h,"bad caught",(z&bad&w).sum(),(bad&w).sum(),"good flagged",(z&good&w).sum(),(good&w).sum(),"lowest silent",round(p["cov"][w&~z].min(),3))
