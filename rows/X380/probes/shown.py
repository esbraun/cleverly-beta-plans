"""Does 'shown' in tab2.py mean that the estimate gives an interval? Refits every draw with a main error over 10 times the median in two designs."""
import sys,glob,pickle,os; os.environ["OPENBLAS_NUM_THREADS"]="1"; sys.path[:0]=['/tmp/x380','.']
import numpy as np
from joblib import Parallel,delayed
def f(fit,n,z,J,x):
    import warnings; warnings.simplefilter("ignore")
    from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as msm
    d=law.DESIGNS_BY_NAME[n]; r=msm.fit_draw(fit,d,J,law.draw(d,J,z,D.draw_seed(n,z,J,x,"property",msm.SEED),latent="scaled")); o=[]
    for q in msm.estimands(n):
        e=r.estimates[q.name]
        try: c=e.ci; o.append((c[1]-c[0]))
        except Exception: o.append(np.nan)
    return o
for g in sorted(glob.glob('/tmp/x380/cf2~*k3_l2_censored_survival*'))+sorted(glob.glob('/tmp/x380/cf2~*k3_l3_none_survival*')):
    fit,n,z,J=g.split('/')[-1][:-4].split('~')[1:5]; ok=[r for r in pickle.load(open(g,'rb')) if len(r)>3 and r[3]]
    c=lambda k,i:np.array([np.concatenate([w[k][i] for w in r[3]]) for r in ok]); d=np.array([np.concatenate([w["df"] for w in r[3]]) for r in ok])
    s=(d>=2)&(c("main",1)<=.01)&np.isfinite(np.array([r[2] for r in ok])); q=np.where(s,c("main",0)/np.median(c("main",0),0),0); i=np.flatnonzero((q>10).any(1))
    w=np.array(Parallel(n_jobs=4)(delayed(f)(fit,n,z,int(J),ok[k][0]) for k in i)); b=q[i]>10
    print(n,"over 10:",b.sum(),"of them with an interval:",np.isfinite(w[b]).sum(),"over 30:",(q[i]>30).sum(),"with an interval:",np.isfinite(w[q[i]>30]).sum(),"width quantiles",np.nanquantile(w[b],[.1,.5,.9]).round(1))
