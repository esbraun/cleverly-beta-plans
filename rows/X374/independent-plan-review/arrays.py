"""Arrays: how often does best drop an iterate that passed? free/raw basis, bounded/Newton."""
import sys,numpy as np,collections
from scipy.special import expit,logit
from cleverly.fluctuation._score import StopContext
from cleverly.fluctuation.iterative import InitialFit, solve_fluctuation
from cleverly.fluctuation.submodel import Submodel
from cleverly.utils.bounds import OutcomeFloor
which=sys.argv[1]; R=int(sys.argv[2])
def one(seed,free,newton,rule,alpha,bound,pilot):
    r=np.random.default_rng([7,seed]); n=int(r.choice([60,120,400])); g=r.integers(0,3,n); x=r.normal(size=n)
    a=r.binomial(1,.5,n).astype(float); ps=expit(.8*x)if seed%2 else np.full(n,.5); a=r.binomial(1,ps).astype(float)
    p0=expit(-.8+.6*x+.5*a+np.array([-.5,0,.5])[g]); y=r.binomial(1,p0).astype(float)
    q={'mild':expit(-.8+.3*x),'flat':np.full(n,y.mean()),'rare':np.where((g==2)&(a==1),.02,p0),'noise':expit(logit(p0)+r.normal(size=n))}[pilot]
    if free: H=(a/ps)[:,None]*np.eye(3)[g]
    else: H=np.column_stack([a/ps,(1-a)/(1-ps)])
    w=np.ones(n)
    if seed%5==0: w=r.exponential(size=n); w[:n//10]=0
    def go(it): return solve_fluctuation(y,InitialFit(q,{1.:q}),Submodel(H,{1.:H},tuple('abc')[:H.shape[1]],'x',free_basis=free),w,
        step_bound=None if newton else bound,max_iter=300,warn=False,stopping=rule,
        stop=None if rule=='relative' else StopContext(None,1.),iterate=it,floor=OutcomeFloor.fixed(alpha))
    try: l=go('last'); b=go('best')
    except Exception as e: return 'err '+type(e).__name__
    if l.converged and not b.converged: return 'REV'
    if b.converged and l.converged: return 'same' if b.best_iterate==b.n_iter else 'earlier?'
    return 'unsolved'
if which=='newton': S=[(True,True,rule,al,None,p) for rule in('scaled_var','sample_size','relative') for al in(.9995,.9,.8,.7,.6) for p in('mild','noise','rare')]
elif which=='free': S=[(True,False,rule,.9995,b,p) for rule in('relative','scaled_var','sample_size') for b in(.5,.1) for p in('mild','flat','rare','noise')]
else: S=[(False,False,rule,.9995,b,p) for rule in('relative','scaled_var','sample_size') for b in(.5,.1,.05) for p in('mild','rare','noise')]
for s in S: print(s,dict(collections.Counter(one(i,*s) for i in range(R))),flush=True)
