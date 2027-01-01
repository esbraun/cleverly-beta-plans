"""Direct check of replacement on the B1 witness and at cancellation."""
from unittest.mock import patch
import numpy as np
import replay as r
from repro import fit
from cleverly.estimators.serialize import loads,dumps

cuts,reach=r.fix.cuts,r.reach
n=np.random.default_rng([399,77001,r.c.SEED["ref_p2"],5]).choice(2,2000,p=[.75,.25]).sum()
def check(order,y,alpha,value,wb,wo,p,t,B,O,U):
    idx,k,v,q=cuts(order,y,alpha,value)
    ds=[]
    for j in k[np.isnan(v)]:
        assert j+1==n
        s=idx[:n]
        M=lambda x:p[s]*x+(1-p[s])*np.exp(t)*x/(1+(np.exp(t)-1)*x)
        print('fit',n,B,O,U[s].mean(),p[s].mean(),M(U[s]).mean())
        for T in (0,.22,1):
            d=M(T)-M(U[s])
            b=np.clip(B+wb[s]@d,0,1)
            o=O+wo[s]@d
            ds.append(abs(B/O-b/o))
            print(T,b,o,ds[-1])
    z=reach(order,y,alpha,value,wb,wo,p,t,B,O,U)
    if ds: np.testing.assert_allclose(z,max(ds),atol=1e-12)
    return z

def oracle(*args):
    idx,k,v,q=cuts(*args)
    return idx,k,np.where(np.isnan(v),0,v),np.where(np.isnan(v),.22,q)

for fun in (check,reach):
    with patch.object(r,'reach',fun),patch.object(r.fix,'cuts',cuts if fun==check else oracle):
        print(r.one('ref_p2',5)[1])

for step in (1,-1):
    w=np.array([1.,0.,3.])[::step]*(1 if step==1 else 37)
    mass=w[w>0]/w.sum()
    for O in (.25,np.nextafter(.25,1),.20):
        r.poles.clear()
        z=reach(np.ones(2),np.full(2,np.nan),.05,None,0*mass,.5*mass,
                np.ones(2),2,.05,O,np.full(2,.5))
        assert len(r.poles)==1
        np.testing.assert_allclose(z,.05/O-.05/(O+.25))
        print(step,O,r.poles,z)

f=fit(cross_fit=True,n_folds=3,repeats=3)
x=r.trial(f,[2.])
print(x.to_string(index=False))
for other in (loads(dumps(f)),fit(cross_fit=True,n_folds=3,repeats=3)):
    np.testing.assert_allclose(x.std_err,r.trial(other,[2.]).std_err,atol=1e-10)
