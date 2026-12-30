"""Trial, not declared: a node whose declared bound excludes the data takes separated_score_plugin.
Usage: excluded.py samples. Part 1: jackknife, law D. Part 2: influence-curve variance, independent rows."""
import os
for k in('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS'): os.environ[k]='1'
import sys,warnings,importlib
from small import *
from multiprocessing import Pool
E=importlib.import_module('cleverly.longitudinal.estimator'); shipped=E._separated
def trial(fit): return shipped(fit) or any(s.fluctuation is not None and s.fluctuation.failure=='bound_excludes_data' for s in fit.steps)
KS=('ey_regimen[one]','ey_regimen[zero]','ate_regimen[one vs zero]')
def one(t):
    J,p,s=t; warnings.filterwarnings('ignore'); J=int(J); n=12*J if J else 200; r=np.random.default_rng(s); a=np.arange(n)%2
    d=pd.DataFrame(dict(g=np.arange(n)//12,w=r.normal(size=n),a=a,y=r.binomial(1,np.where(a,p,.32))))
    kw=dict(id='g') if J else {}
    h=LongitudinalData.from_frame(d,baseline=['w'],treatment=['a'],outcome='y',**kw); out=[]
    for f,o in((shipped,dict(node_bounds={1:(.03,1.)})),(trial,dict(node_bounds={1:(.03,1.)})),(shipped,{})):
        with patch.object(E,'_separated',f):
            q=go(LTMLE,h,regimens={'zero':[0],'one':[1]},n_folds=1,outcome_learner=LinearRegression(),treatment_learner=LR(),**(dict(cluster_variance='jackknife') if J else {}),**o)
        out.append(q)
    return J,p,out
if __name__=='__main__':
    C=[tuple(map(float,c.split(':'))) for c in sys.argv[2:]] or [(8,.05),(8,.10),(20,.05),(0,.03),(0,.05),(0,.08)]; N=int(sys.argv[1])
    with Pool(4) as P: R=P.map(one,[(J,p,80000+i) for J,p in C for i in range(N)],chunksize=5)
    for J,p in C:
        T=dict(zip(KS,(p,.32,p-.32)))
        for k in KS:
            q=[[o['est'][k] for o in x[2]] for x in R if x[:2]==(J,p)]; c=lambda e:e[2][0]<=T[k]<=e[2][1]
            m=lambda v:f'{np.mean(v):.3f}' if v else '  -  '
            lost=[e for e in q if e[0][1] is not None and e[1][1] is None]; kept=[e for e in q if e[1][1] is not None]
            worst=max([max(abs(u-v) for u,v in zip([*e[0][:2],*e[0][2]],[*e[1][:2],*e[1][2]])) for e in kept],default=0.); assert worst<1e-9,(worst,[e for e in kept if e[0]!=e[1]][:2])
            print(f'{J or "indep":5} {p:.2f} {k[:15]:15s} shown {sum(e[0][1] is not None for e in q):4d} cover {m([c(e[0]) for e in q if e[0][1] is not None])} | taken {len(lost):4d} cover {m([c(e[0]) for e in lost])} unbounded {m([c(e[2]) for e in lost if e[2][1] is not None])} | kept {len(kept):4d} cover {m([c(e[0]) for e in kept])}')
