from signalprobe import *
g=5*2.**-27
delta=7.5*eps
h,a,b,r=balanced(1600)
s=-.5*h
z=s+g*h+delta*b
tau=np.where(h,-.5,b*.5)
p=.5+(2*a-1)*tau/2
y=(((np.arange(h.size)//16)%2*2+(r>0))<4*p).astype(float)
d=pd.DataFrame(dict(S=s,Z=z,W=b,A=a,Y=y,psu=np.arange(h.size)//32))
kw=dict(cluster='psu',cross_fit=True,n_folds=10,random_state=381,treatment_learner=DummyClassifier(strategy='uniform'),outcome_learner=DummyClassifier(strategy='uniform'))
print('gap/spread',np.mean((s-z)**2)**.5/s.std(),'delta',delta,'exact', (delta-delta**2-g*g)/2)
print(d.groupby(['S','W','A']).Y.mean())
for direct in [False,True]:
 with pytest.MonkeyPatch.context() as m:
    if direct:
        old=ec._difference_columns
        m.setattr(ec,'_difference_columns',lambda x:np.column_stack([old(x)[:,:2],b]))
    try:
        q=assess(d,**kw); v=q[key]
        print('direct' if direct else 'stock',q.span['rank'],q.status,'%.10g SE %.5g'%(v.psi,v.plugin_std_error),v.supplies_inference,q.status_reason[:200])
    except Exception as e:print(type(e).__name__,str(e)[:90])
