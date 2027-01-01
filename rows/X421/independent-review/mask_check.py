import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__file__),'..','probes'))
import numpy as np, cleverly, check as ck
print(cleverly.__file__)
def row(i,n,f=.25,mut=None):
    d,e=ck.sample(i,n)
    if mut: d,e=mut(d,e)
    try: a,wa=ck.fit(d,None,f,True)
    except Exception as x: a=x
    try: b,wb=ck.fit(e,None,f,True)
    except Exception as x: b=x
    if isinstance(a,Exception) or isinstance(b,Exception):
        print(i,n,'deletion:',(type(a).__name__+' '+str(a)[:95]) if isinstance(a,Exception) else 'fits','| padded:',(type(b).__name__+' '+str(b)[:95]) if isinstance(b,Exception) else 'fits'); return
    N,k=len(e),int((e.wt>0).sum()); c=np.sqrt(k*(N-1)/(N*(k-1)))  # padded -> deleted
    u,v=list(a.estimates.values()),list(b.estimates.values())
    print(i,n,'psi gap/SE %.1e'%max(abs(x.psi-y.psi)/x.std_error for x,y in zip(u,v)),'SE after the n factor %.1e'%max(abs(y.std_error*c/x.std_error-1) for x,y in zip(u,v)),
      'kish gap %.1e'%max(abs(p.kish-q.kish) for p,q in zip(a.pair_support,b.pair_support)),'rows equal',[p.rows for p in a.pair_support]==[q.rows for q in b.pair_support],'status equal',[x.inference for x in u]==[x.inference for x in v],'warnings equal',wa==wb,'curve len',len(v[0].influence_curve))
for i in range(6): row(i,500)
for i in range(6,12): row(i,980)
def low(d,e):
    a=(d.A-d.A.min())*3/np.ptp(d.A)+1; e=d.assign(A=a); e.loc[a.idxmin(),'wt']=0.; return e[e.wt>0],e
for i in (16,17,18): row(i,980,.5,low)
