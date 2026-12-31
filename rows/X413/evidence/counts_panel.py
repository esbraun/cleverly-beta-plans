"""Panel law of section 2.4: the followers expected among the histories that hold half of the expected weight variance, by visit."""
import sys, numpy as np, pandas as pd, warnings
from multiprocessing import Pool
warnings.filterwarnings("ignore")
from tests.studies import few_cluster_longitudinal_designs as S, clustered_panel_laws as L
D=L.DESIGNS_BY_NAME["k3_l3_none_end"]; T=S.level_truth(D,"never",None,3)
def dec(c,g):
    k=np.argsort(-c/g*c); v=np.cumsum((c*c/g)[k]); return g[k][:np.searchsorted(v,.5*v[-1])+1].sum()
def one(z):
    j,i=z; f=L.draw(D,j,"equal40",911000+i)
    r,_=S.fit_draw(D,f,j,"ltmle_in_sample","known",exclude=tuple(z.name for z in L.regimens(D) if z.name!="never"))
    e=next(v for k,v in r.estimates.items() if k.startswith("ey"))
    on=np.ones(len(f)); w=np.ones(len(f)); ds=[]
    for k in (1,2,3):
        g=np.asarray(L.treatment_probabilities(D,f.W2,f["L"+str(k)] if k>1 else 0)[:,0],float)*np.ones(len(f))
        m=on>0; ds.append(dec(w[m],g[m])); w=np.where(f["A"+str(k)]==0,w/g,0); on=(w>0)*1.
    d=np.asarray(e.influence_curve); s=np.bincount(np.repeat(np.arange(j),40),d) ; s=s-s.mean()
    return j, e.ci[0]<=T<=e.ci[1], *ds, "columns" in e.support.reason, (s**2).sum()**2/(s**4).sum()
if __name__=="__main__":
    n=int(sys.argv[1]); 
    with Pool(4) as p: o=pd.DataFrame(p.map(one,[(j,i) for j in (39,60,100,200) for i in range(n)],chunksize=5),columns="j cover d1 d2 d3 width rvc".split())
    pd.set_option("display.width",200); print(o.groupby("j").agg(["mean"]).round(3)); print(o.groupby("j")[["d3","rvc"]].quantile([.05,.5,.95]).round(1).unstack())
