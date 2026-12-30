"""See declared-refit-rule.md. The trial marks an excluded node inside refits only. Usage: refit_rule.py samples hazard|mean J:p ..."""
import os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='1'
import sys,warnings,importlib
from small import *
from multiprocessing import Pool
E=importlib.import_module('cleverly.longitudinal.estimator'); shipped=E._separated
inside=[False]
def excluded(fit):
    if fit.hazard is not None:
        return any(node<=fit.horizon and level_read(fit,node,level) for node,level,_ in fit.hazard.bound_excludes_data)
    return any(s.fluctuation is not None and s.fluctuation.failure=='bound_excludes_data' for s in fit.steps)
def level_read(fit,node,level):
    "point regimens only: the level code is the arm, a negative code counts regimens (trial: read by all)"
    return level<0 or int(np.asarray(fit.assignment).reshape(-1)[0])==level
def rule(fit): return shipped(fit) or (inside[0] and excluded(fit))
refit=LTMLE.refit
def marked(self,*a,**k):
    inside[0]=True
    try: return refit(self,*a,**k)
    finally: inside[0]=False
def data(kind,J,p,s):
    n=12*J; r=np.random.default_rng(s); a=np.arange(n)%2; w=r.normal(size=n); q=np.where(a,p,.32); g=np.arange(n)//12
    if kind=='mean': return LongitudinalData.from_frame(pd.DataFrame(dict(g=g,w=w,a=a,y=r.binomial(1,q))),baseline=['w'],treatment=['a'],outcome='y',id='g'),p,.32
    y1=r.binomial(1,.2,n); y2=np.maximum(y1,r.binomial(1,q))
    return LongitudinalData.from_frame(pd.DataFrame(dict(g=g,w=w,a=a,y1=y1,y2=y2)),baseline=['w'],treatment='a',outcome=['y1','y2'],id='g'),.2+.8*p,.2+.8*.32
def one(t):
    kind,J,p,s=t; warnings.filterwarnings('ignore'); h,t1,t0=data(kind,J,p,s)
    kw=dict(n_folds=1,treatment_learner=LR(),cluster_variance='jackknife',regimens={'zero':[0],'one':[1]})
    kw|=dict(outcome_learner=LinearRegression()) if kind=='mean' else dict(outcome_learner=LR(),survival_model='hazard')
    b=dict(node_bounds={1 if kind=='mean' else 2:(.03,1.)}); out=[]
    for f,m,o in((shipped,refit,b),(rule,marked,b),(shipped,refit,{})):
        try:
            with patch.object(E,'_separated',f),patch.object(LTMLE,'refit',m): out.append(go(LTMLE,h,**kw,**o))
        except Exception as e: return kind,J,p,repr(e)[:200],0,0
    return kind,J,p,out,t1,t0
if __name__=='__main__':
    N=int(sys.argv[1]); kind=sys.argv[2]; C=[(int(c.split(':')[0]),float(c.split(':')[1])) for c in sys.argv[3:]]
    with Pool(4) as P: R=P.map(one,[(kind,J,p,90000+i) for J,p in C for i in range(N)],chunksize=5)
    err=[r for r in R if isinstance(r[3],str)]; print(kind,'errors',len(err),[e[3] for e in err[:2]]); R=[r for r in R if not isinstance(r[3],str)]
    for J,p in C:
        G=[r for r in R if r[1:3]==(J,p)]
        for k in(G[0][3][0]['est'] if G else ()):
            tr=lambda r:r[4]-r[5] if 'ate' in k else r[4] if 'one' in k else r[5]
            if 't=1' in k: continue  # truths are for t=2
            q=[([o['est'][k] for o in r[3]],tr(r),r[3][0]['full'][1]) for r in G]; c=lambda e,t:e[2][0]<=t<=e[2][1]
            m=lambda v:f'{np.mean(v):.3f}' if v else '  -  '
            lost=[(e,t,f) for e,t,f in q if e[0][1] is not None and e[1][1] is None]; kept=[(e,t) for e,t,_ in q if e[1][1] is not None]
            assert all(np.allclose([*e[0][:2],*e[0][2]],[*e[1][:2],*e[1][2]],atol=1e-9) for e,_ in kept)
            sil=[(e,t) for e,t,f in lost if not f]
            print(f'{kind} {J:3d} {p:.2f} {k[:32]:32s} shown {sum(e[0][1] is not None for e,_,_ in q):4d} | taken {len(lost):4d} cover {m([c(e[0],t) for e,t,_ in lost])} unbounded {m([c(e[2],t) for e,t,_ in lost if e[2][1] is not None])} (full converged {len(sil)} cover {m([c(e[0],t) for e,t in sil])}) | kept {len(kept):4d} cover {m([c(e[0],t) for e,t in kept])}')
