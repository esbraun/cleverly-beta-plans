"""Does the count tell the failing longitudinal laws from the sound ones? Drawn counts beside the committed coverage of the study, all draws."""
import re, numpy as np, pandas as pd
from tests.studies import clustered_panel_laws as L
p=pd.read_csv("tests/canonical/few_cluster_longitudinal_designs/properties.csv",usecols=["cell","all_draw_coverage","requested_draws","replicates","withheld_draws"])
p["shown"]=(p.replicates-p.withheld_draws)/p.requested_draws; p["cov"]=p.all_draw_coverage/p.shown
x=p.cell.str.extract(r"^(?P<est>.+?)-(?P<d>k\d_l\d_none_end)-ey_regimen\[(?P<r>never|always|middle)\]__(?P<sz>equal40)__j(?P<j>\d+)__t_reference$")
p=p.join(x).dropna(subset=["d"]); p=p[p.shown>=.98]; p["j"]=p.j.astype(int)
def dec(c,g):
    k=np.argsort(-c*c/g); v=np.cumsum((c*c/g)[k]); return g[k][:np.searchsorted(v,.5*v[-1])+1].sum()
rows=[]
for (d,r,j),q in p.groupby(["d","r","j"]):
    D=L.DESIGNS_BY_NAME[d]; reg=next(z for z in L.regimens(D) if z.name==r); K=int(d[1]); v=[]
    for i in range(20):
        f=L.draw(D,j,"equal40",70000+i); on=np.ones(len(f),bool); w=np.ones(len(f)); m=np.inf
        for k in range(1,K+1):
            a=reg.level[k-1]; g=np.asarray(L.treatment_probabilities(D,f.W2,f["L"+str(k)] if k>1 else 0)[:,a],float)*np.ones(len(f))
            m=min(m,dec(w[on],g[on])); on&=(f["A"+str(k)]==a).values; w=np.where(on,w/g,0)
        v.append(m)
    v=np.array(v)
    for e,c in q.groupby("est")["cov"]: rows.append((d,r,j,e,c.mean(),np.median(v),(v<10).mean()))
o=pd.DataFrame(rows,columns="design regimen j est cover count fires".split())
o["bin"]=pd.cut(o["count"],[0,1,3,10,20,1e9]); pd.set_option("display.width",200)
print(o.groupby("bin",observed=True)["cover"].agg(["size","min","median",lambda s:(s<.9).mean(),lambda s:(s<.92).mean()]).round(3))
b=o[o.cover<.9]; print(len(o),len(b),"missed, and count over 10:",(b["count"]>=10).sum()); print(b.sort_values("count").tail(6)); print(o[o["count"]<10].groupby("j").cover.agg(["size","min","median"]))
print(p.est.unique())
