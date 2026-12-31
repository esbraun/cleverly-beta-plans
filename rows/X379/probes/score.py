"""Check one rounding rule on the actual final iterate. Never accept singular information."""
from retry import *
from itertools import product
from scipy.optimize import linprog
from collections import Counter
src=inspect.getsource(p.logistic_newton)
src=src.replace('    if not converged:', '''    if not converged:
        lim=64*np.finfo(float).eps*(abs(zs).T@(w*np.maximum(1,abs(zs)@abs(beta))))/total
        if np.all(abs(score)<=lim):
            converged=True
    if not converged:''')
ns={}
exec(src,p.__dict__,ns)
scorefit=ns['logistic_newton']
for c,s in [(-4,.1),(-4,.3),(-7,.3),(-9,.3),(-7,.1),(-9,.1)]:
    count=Counter()
    worst=0
    for seed in range(200):
        g=np.random.default_rng(seed)
        x=g.normal(size=400)
        a=g.binomial(1,expit(x))
        q=expit(c+s*x)
        z=M().design_matrix(q)
        try: b,diag=scorefit(z,a,np.ones(400),label='trial')
        except p.DataError as e:
            count['singular' if 'singular' in str(e) else 'stalled']+=1
            continue
        count['accepted']+=1
        v=z[:,1]
        B=basis(v,v.mean(),v.std(),3)
        h,_=p.logistic_newton(B,a,np.ones(400),label='reference')
        worst=max(worst,max(abs(expit(z@b)-expit(B@h))))
    print(c,s,count,worst,flush=True)
cases=0
for d in range(1,5):
    v=np.arange(-2.,3.)
    B=np.vander(v,d+1,increasing=True)
    for labels in product((0,.5,1),repeat=5):
        y=np.array(labels)
        A=B*(2*y-1)[:,None]
        E=B[y==.5]
        # Weak sign constraints, strict somewhere iff sum of margins can reach one.
        result=linprog(np.zeros(d+1),A_ub=-np.vstack([A,A.sum(axis=0)]),
            b_ub=np.r_[np.zeros(5),-1],A_eq=E,b_eq=np.zeros(len(E)),bounds=(None,None),
            method='highs',options={'threads':1})
        assert result.status in (0,2)
        try: check(v,y,d)
        except p.DataError: assert result.success
        else: assert not result.success
        cases+=1
print('LP agreement',cases)
