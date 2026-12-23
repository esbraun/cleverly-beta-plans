"""T49/T50 in-sample cells: spline columns within an arm, the smallest arm, and main's label."""
import warnings; warnings.simplefilter("ignore")
import sys; sys.path.insert(0,"."); import collections, inspect, numpy as np
from tests.studies import projection_compositions as m
from sklearn.preprocessing import SplineTransformer
G={g.label if hasattr(g,"label") else g.name:g for g in (m.GROUPS.values() if hasattr(m.GROUPS,"values") else m.GROUPS)}
for k in ("insample_2k","insample_crr_2k","mtreat_4k","mtreat_both_4k","mtreat_crr_4k"):
    g=G[k]; L=m.learners(g); c=collections.Counter(); r=[]; q=None
    for i in range(int(sys.argv[1])):
        fr,_=m.draw_from_seed(k,g.n,70000+i)
        a=fr["A"].to_numpy(float); o=np.isfinite(fr["Y"].to_numpy(float))
        covs=[x for x in fr.columns if x.startswith("W")][:3]
        arm=min(((a==v)&o).sum() for v in (0,1)); X=fr[covs].to_numpy(float)
        cols=SplineTransformer(n_knots=5,degree=3).fit_transform(X).shape[1]; r.append((cols/arm,arm,cols))
        if i<6:
            f=m._fit(g,fr,i); f=getattr(f,"single",lambda:f)() if hasattr(f,"single") else f
            es=getattr(f,"estimates",None) or {}
            for v in es.values(): c[(v.support.row,v.support.label)]+=1
    r=np.array(r,float); print(k,"n",g.n,"spline columns",r[0,2],"covs",covs,"smallest arm max",r[:,1].max(),"mean %.0f"%r[:,1].mean(),"ratio min %.4f mean %.4f past .02 in %.2f"%(r[:,0].min(),r[:,0].mean(),(r[:,0]>.02).mean()),dict(c)); print("    learner",str(L)[:400].replace("\n"," "))
