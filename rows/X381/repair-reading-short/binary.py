from edge import *
def trial(shift,delta=1.7e-15,g=1e-7,j=800,direct=False):
    h,a,b,r=balanced(j)
    s=-.5*h
    z=s+g*h+delta*b
    z[0]+=shift
    y=np.where(h,(1+r)/2,(1+b*(2*a-1))/2)
    # Change one of four outcomes in each arm and sign cell for finite logits.
    flip=(np.arange(len(y))%32<8) & (r>0)
    y[flip]=1-y[flip]
    d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=np.arange(s.size)//32))
    print(shift,delta,direct,end=' ')
    with pytest.MonkeyPatch.context() as m:
        if direct:
            f=ec._difference_columns
            m.setattr(ec,'_difference_columns',lambda x:np.column_stack([f(x)[:,:2],np.where(h,0.,z/delta)]))
        try:
            q=assess(d,cluster='psu',cross_fit=True,n_folds=10,random_state=381,
                treatment_learner=DummyClassifier(strategy='uniform'),
                outcome_learner=DummyClassifier(strategy='uniform'))
            p=q[key]
            print(q.span['rank'],q.status,p.psi,p.plugin_std_error,p.supplies_inference,p.std_error,q.status_reason[:80])
        except Exception as e:print(type(e).__name__,str(e)[:120])
if __name__=='__main__':
    for t in (0.,1.1e-17,1.2e-17):
        for direct in (False,True):trial(t,j=1600,direct=direct)



