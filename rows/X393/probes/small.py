"""See declared-small.md. Usage: small.py out first last"""
from screen import *
from unittest.mock import patch
from cleverly.longitudinal.estimator import _separated,constant_nodes
def flags(x):
    """(open, any flag) of one refit"""
    op=fl=False
    for d in x.repeats:
        for s in getattr(d,'fluctuations',{}).values():
            fl|=not s.converged; op|=not s.converged and s.separation is None
        for f in getattr(d,'fits',{}).values():
            fl|=not f.converged
            if f.converged or _separated(f): continue
            c=set(constant_nodes(f))
            op|=any(s.fluctuation is not None and s.time not in c and not s.fluctuation.converged and s.fluctuation.separation is None for s in f.steps)
    return bool(op),bool(fl)
def go(cls,data,**kw):
    seen=[]; ref=cls.refit
    def see(*a,**k):
        y=ref(*a,**k); seen.append(flags(y)); return y
    with patch.object(cls,'refit',see): x=cls(simultaneous=False,random_state=0,**kw).fit(data)
    if hasattr(x,'single'): x=x.single()
    return dict(full=flags(x),open=sum(a for a,_ in seen),flag=sum(b for _,b in seen),n=len(seen),
        est={k:[float(e.psi),float(e.std_error) if e.supplies_inference else None,list(map(float,e.ci)) if e.supplies_inference else None] for k,e in x.estimates.items()})
def P(d,J,C=1.,**o):
    return go(TMLE,CausalData.from_frame(d,outcome='Y',treatment='A',covariates=['W'],weights='wt',replicates=jk(d,J)),
       outcome_learner=LogisticRegression(C=C,max_iter=1000),treatment_learner=LR(),cross_fit=False,estimands=('ate',),replicate_variance='refit',**o)
cap=lambda b,k,**o:dict(step_bound=b,max_iter=k,**o)
if __name__=='__main__':
    with open(sys.argv[1],'w') as f:
        for seed in range(int(sys.argv[2]),int(sys.argv[3])):
            d=point(seed,20,15,0); d['wt']=1.
            jobs={('A','default'):lambda:P(d,20),('A','.1x5'):lambda:P(d,20,**cap(.1,5)),('A','1e-5x1'):lambda:P(d,20,**cap(1e-5,1)),
              **{('A','.05x20 '+r):(lambda r=r:P(d,20,**cap(.05,20,stopping=r))) for r in('relative','sample_size','scaled_var')},
              ('B','default'):lambda:P(d,20,C=.04),('B','.1x5'):lambda:P(d,20,C=.04,**cap(.1,5))}
            c=point(seed,20,48,1); c['wt']=1.
            jobs|={('C','default'):lambda:P(c,20),('C','alpha .99'):lambda:P(c,20,alpha=.99)}
            r=np.random.default_rng(seed); a=np.arange(96)%2
            h=LongitudinalData.from_frame(pd.DataFrame(dict(g=np.arange(96)//12,w=r.normal(size=96),a=a,y=r.binomial(1,np.where(a,.05,.32)))),baseline=['w'],treatment=['a'],outcome='y',id='g')
            L=lambda **o:go(LTMLE,h,regimens={'zero':[0],'one':[1]},n_folds=1,outcome_learner=LinearRegression(),treatment_learner=LR(),cluster_variance='jackknife',**o)
            jobs|={('D','default'):lambda:L(),('D','bound .03'):lambda:L(node_bounds={1:(.03,1.)})}
            for (law,s),job in jobs.items():
                try: q=job()
                except Exception as e: q=dict(error=type(e).__name__+' '+str(e)[:80])
                print(json.dumps(dict(law=law,set=s,seed=seed,**q)),file=f,flush=True)
