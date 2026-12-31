from common import *
from sklearn.dummy import DummyClassifier,DummyRegressor
# Record own and the ratio even when the shipped fit skips it.
ns=vars(ec).copy()
exec(inspect.getsource(ec._pair_lost).replace('if own <= _PAIR_ROUNDING:', 'global se; se=own\n    if own==0:'),ns)
raw=ec._pair_lost
def spy(*x):
    result=raw(*x)
    unmasked=ns['_pair_lost'](*x)
    print('held',x[-1],'own/eps %.4g share %.4g ratio %.4g'%(ns['se']/np.finfo(float).eps,result[0],unmasked[1]),end=' ')
    return result
ec._pair_lost=spy
def probe(shift,delta=1.7e-15,scale='difference',direct=False,g=1e-7,j=80):
    h,a,b,r=balanced(j)
    s=-.5*h
    z=s+g*h+delta*b
    y=.5+.15*(2*a-1)*b+.05*r
    y[9]+=shift
    d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=np.arange(s.size)//16))
    print(shift,delta,scale,direct,end=' ')
    with pytest.MonkeyPatch.context() as m:
        if direct:
            f=ec._difference_columns
            m.setattr(ec,'_difference_columns',lambda x:np.column_stack([f(x)[:,:2],b]))
        try:
            q=assess(d,scale,cluster='psu',cross_fit=True,n_folds=5,random_state=381,
               treatment_learner=DummyClassifier(strategy='uniform'),
               outcome_learner=DummyRegressor(strategy='constant',constant=.5),q_bounds=(0.,1.))
            p=q[key]
            print(q.span['rank'],q.status,p.psi,p.plugin_std_error,p.supplies_inference,p.std_error)
        except Exception as e:print(type(e).__name__,str(e)[:98])
if __name__=='__main__':
    for t in (0.,7e-13,8e-13,9e-13,1e-12):
        for direct in (False,True):probe(t,direct=direct)
    for scale in SCALES:
        for delta in (1.77e-15,1.79e-15,1e-11):probe(0.,delta,scale)


