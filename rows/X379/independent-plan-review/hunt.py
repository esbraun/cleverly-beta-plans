"""Raw successes of today that the new admission check would refuse."""
import sys; sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]/'probes'))
import numpy as np, retry
from cleverly.learners.parametric import ParametricMechanism as M
from scipy.special import expit
g=np.random.default_rng(3); c={}
for t in range(20000):
    d=int(g.integers(1,5)); K=int(g.integers(2,9)); n=int(g.integers(K,40)); v=g.normal(size=K)*g.choice([.3,1,5]); i=np.r_[np.arange(K),g.integers(0,K,n-K)]
    y=(g.random(n)<expit(g.normal()+g.normal()*3*v[i]))*1.; w=10.**g.uniform(-16,0,n) if t%2 else np.ones(n)
    q=expit(v[i]); res=[]
    m=M(degree=d)
    try: retry.base(m,q,y,w); r='ok'
    except Exception as e: r='fail'
    try: retry.check(m.design_matrix(q)[:,1],y,d); k='ok'
    except Exception as e: k=str(e)
    s='-'
    if k=='ok' and r=='fail':
        try: retry.fit(m,q,y,w); s='rescued'
        except Exception as e: s=str(e)[:30]
    c[t%2,r,k,s]=c.get((t%2,r,k,s),0)+1
    if r=='ok' and k!='ok': print('REFUSED NOW',d,K,n,m.diagnostics_.iterations,m.diagnostics_.reciprocal_condition,max(abs(m.coef_)))
for k,v in sorted(c.items()): print(k,v)
