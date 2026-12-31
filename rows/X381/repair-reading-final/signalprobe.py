from common import *
from sklearn.dummy import DummyClassifier, DummyRegressor
eps=np.finfo(float).eps
def monitor():
 raw=ec._pair_lost
 ns=vars(ec).copy()
 src=inspect.getsource(raw).replace("if own <= _PAIR_ROUNDING:", "if False:").replace("return outside, 0.0 if held and missed <= _PAIR_ROUNDING else missed / own","return own,missed")
 src=src.replace("return outside, (abs(mean) + 2.0 * error(centred)) / own","return own,abs(mean) + 2.0 * error(centred)")
 assert "return own," in src
 exec(src,ns)
 def spy(*x):
    o,m=ns['_pair_lost'](*x)
    v=raw(*x)
    print("held",x[-1],"own %.4g eps missed %.4g eps share %.4g ratio %.6g -> %.4g"%(o/eps,m/eps,v[0],m/o if o else np.inf,v[1]),end=" ")
    return v
 ec._pair_lost=spy
if hasattr(ec,'_PAIR_ROUNDING'):monitor()
def trial(g,delta,f=1,j=160,shift=0.,binary=True):
 h,a,b,r=balanced(j)
 s=-.5*h
 z=s+g*h+delta*b
 tau=np.where(h,-.5+g/2 if g>.01 else -.5,b*.5)
 y=.5+(2*a-1)*tau/2
 if binary:
    # each cluster has 16 repeats of each (h,arm,sign) cell
    y=(((np.arange(h.size)//16)%8*2+(r>0))<16*y).astype(float)
    learner=DummyClassifier(strategy='uniform')
 else:
    y=y+.15*r
    y[9]+=shift
    learner=DummyRegressor(strategy='constant',constant=.5)
 d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=np.arange(h.size)//(128 if binary else 16),wt=np.where(h,1.,f)))
 kw=dict(cluster='psu',cross_fit=True,n_folds=5,random_state=381,treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=learner)
 if not binary:kw.update(q_bounds=(0.,1.))
 if f!=1:kw.update(weights='wt')
 print('g',g,'delta',delta,'weight',f,'shift',shift,'exact', (f*(delta-delta**2)-(g*g if g<.01 else 0)+4*g*(2*a[9]-1)*shift/(len(y)/2))/(1+f))
 for direct in [False,True]:
    with pytest.MonkeyPatch.context() as m:
        if direct:
            old=ec._difference_columns
            m.setattr(ec,'_difference_columns',lambda x:np.column_stack([old(x)[:,:2],b]))
        try:
            q=assess(d,**kw); p=q[key]
            print('direct' if direct else 'stock',q.span['rank'],q.status,'%.10g SE %.5g'%(p.psi,p.plugin_std_error),p.supplies_inference)
        except Exception as e:print(type(e).__name__,str(e)[:78])
if __name__=='__main__':
 trial(2**-25,7*eps,j=800)
 trial(2**-22,7*eps,128,j=800)
 for shift in [0.,6e-13,9e-13,1.2e-12]:
    trial(.25,3*eps,shift=shift,binary=False)

