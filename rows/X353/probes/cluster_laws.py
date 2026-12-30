"""Random laws of clusters that fail together, one visit, known masses. How often no event comes with a hidden error above the reach: cuts by rows only, and with cuts by the cluster total. The reach alone, without the variance term's floor. cluster_laws.py LAWS"""
import sys; import numpy as np; h=lambda m:1-.025**(1/m)
def cuts(key,units,mass):
    o=np.argsort(-key,kind="stable"); k=key[o]; end=np.append(k[1:]<k[:-1],True); return (h(np.cumsum(units[o])[end])*np.cumsum(mass[o])[end]).max()
KMIN=int(sys.argv[2]); rng=np.random.default_rng(5); L=lambda a,b:np.exp(rng.uniform(np.log(a),np.log(b))); T=[]
for _ in range(int(sys.argv[1])):
    J=rng.integers(2,5); K=np.array([round(L(KMIN,500)) for _ in range(J)]); s=np.array([round(L(1,60)) for _ in range(J)]); w=np.array([L(1,30) for _ in range(J)]) if rng.random()<.5 else np.ones(J); d=np.array([L(.003,.9) if rng.random()<.6 else 0. for _ in range(J)])
    if d.max()==0: continue
    mass=K*s*w; err=(mass*d).sum()/mass.sum(); none=np.prod((1-d)**K); mass=mass/mass.sum()
    if none<.002: continue
    a=cuts(w,K,mass); b=max(a,cuts(s*w,K,mass)); T.append((none*(err>a),none*(err>b),none*(err>1.25*b),K[d>0].min(),b/a))
T=np.array(T); print(len(T),"laws"); f=T[:,3]>=20
for n,c in (("rows only",0),("with cluster totals",1),("  short by over a quarter",2)): x=T[:,c]; print(f"{n:28s} worst {x.max():.3f} over .03: {(x>.03).sum()}, over .05: {(x>.05).sum()}; every group at risk has 20 clusters or more ({f.sum()} laws): worst {x[f].max():.3f}, over .03: {(x[f]>.03).sum()}")
print("reach over rows only: median",np.median(T[:,4]).round(2),"95%",np.quantile(T[:,4],.95).round(2))
