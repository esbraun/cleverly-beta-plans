import sys; sys.argv=["x","none","none"]
src=open("diff.py").read(); exec(src[:src.index('if __name__')])
rg=np.random.default_rng(5); m=1000; cnt={}
one=M("one",lambda a,h:np.ones(len(a))); 
from cleverly.longitudinal import Regimen
for rep in range(20):
    A1=rg.integers(0,2,m); A2=rg.integers(0,2,m); A2[(A1==0)&(rg.uniform(size=m)<.3)]=2; i=rg.choice(np.flatnonzero(A1==1),2,replace=False); A2[i]=2
    d=pd.DataFrame(dict(W=rg.normal(size=m),A1=A1,A2=A2)); d["Y"]=d.A2+rg.normal(size=m)
    low=M("low",lambda a,h:np.minimum(np.asarray(a),1)); k2=M("two",lambda a,h:np.full(len(a),2.))
    for E in (L.LTMLE,L.SDR):
        try:
            r=E([L.DynamicRegimen("q",(1,fp((low,k2))))],outcome_learner=LinearRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),n_folds=2,q_bounds=(-5.,8.),random_state=rep,simultaneous=False).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["W"]); o="ran"
        except Exception as e: o=type(e).__name__+": "+str(e)[:70]
        cnt[E.__name__,o]=cnt.get((E.__name__,o),0)+1
for k,v in cnt.items(): print(k,v)
