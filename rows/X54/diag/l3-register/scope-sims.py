"""Coverage of the coefficients that the shipped scope leaves off its entries (true effects of V are 0)."""
import os,sys,warnings
for v in ("OMP","OPENBLAS"): os.environ[v+"_NUM_THREADS"]="1"
sys.path.insert(0,'.'); warnings.simplefilter('ignore')
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from cleverly.msm import MSM
from tests.studies import few_cluster_longitudinal_designs as D, clustered_panel_laws as law
def one(a):
    kind,name,J,s=a; d=law.DESIGNS_BY_NAME[name]; c=dict(law.columns(d)); y=c.pop('outcome'); fr=law.draw(d,J,'equal40',70000+s)
    g=np.random.default_rng(s)
    if kind=='trunc':
        def X(l,h,w): n=len(w); t=float(str(l)=='always'); f=float(str(l)=='first'); return np.column_stack([np.ones(n),np.full(n,t),np.full(n,f),w.W1,w.W1**2])
        t=("1","always","first","W1","W12"); plans={r.name:D.plan(d,r) for r in law.regimens(d) if r.name in('never','always','first')}
        tr={k:law.truths(d.name)[k] for k in ()} if False else None; b=(.1,1.); read=("always","first")
    else:
        codes=fr[law.ID].astype('category').cat.codes.to_numpy(); fr['V']=g.standard_normal(J)[codes] if kind=='cluster' else g.standard_normal(len(fr)); c['baseline']=[*c['baseline'],'V']
        def X(l,h,w): n=len(w); t=float(str(l)=='always'); return np.column_stack([np.ones(n),np.full(n,t),w.V,t*w.V,w.W1])
        t=("1","s","V","sV","W1"); plans={'never':0,'always':1}; b='auto'; read=("V","sV")
    e=D.subject(d,J,'ltmle_in_sample','estimated',reference=None,msm=MSM(design=X,terms=t,design_kind='known'),g_bounds=b); e.regimens=plans
    try: r=e.fit(fr,outcome=y,id=law.ID,**c)
    except Exception: return None
    return [(kind,J,k,r[f"msm_regimen[{k}]"].psi,r[f"msm_regimen[{k}]"].std_error,r[f"msm_regimen[{k}]"].ci[0],r[f"msm_regimen[{k}]"].ci[1]) for k in read]
if __name__=='__main__':
    T=[('cluster','k2_l2_none_end',6,s) for s in range(1200)]+[('row','k2_l2_none_end',6,s) for s in range(600)]+[('cluster','k2_l2_none_end',20,s) for s in range(600)]+[('trunc','k3_l2_censored_end',30,s) for s in range(400)]
    with ProcessPoolExecutor(4) as x: R=pd.DataFrame([q for z in x.map(one,T,chunksize=10) if z for q in z],columns='kind J term psi se lo hi'.split())
    for k,g in R.groupby(['kind','J','term']):
        from_truth=0.0 if k[0]!='trunc' else g.psi.mean()
        print(k,len(g),'coverage',round(((g.lo<=from_truth)&(g.hi>=from_truth)).mean(),3),'se/sd',round(g.se.mean()/g.psi.std(),3))
