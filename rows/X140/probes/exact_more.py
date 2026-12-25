"""Three treatment levels, and an outer split: the bits of every trial"""
import sys; which=sys.argv[1]; sys.argv=['x','make,400,3,10,6,plain,2','30','0']
s=open('exact_check.py').read().split("try:\n    while True")[0]; exec(s); LIM=28
try:
    for seed in range(50):
        rng=np.random.default_rng(seed); n=500; W=rng.normal(size=(n,3)); lev=3 if which=="levels" else 2
        A=rng.integers(0,lev,size=n) if lev==3 else rng.binomial(1,expit(2*W[:,0])); T=10; hz=expit(-3+.5*W[:,0]-.3*A); c=expit(-3.2+.8*W[:,1]); ev=np.full(n,T); d=np.zeros(n,int); al=np.ones(n,bool)
        for k in range(1,T+1):
            X=al&(rng.random(n)<c)&(k>1); ev[X]=k-1; al&=~X; E=al&(rng.random(n)<hz); ev[E]=k; d[E]=1; al&=~E
        df=pd.DataFrame(W,columns=list("xyz")); df["time"]=ev.astype(float); df["event"]=d; df["A"]=A
        dd=LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=list("xyz"))
        kw={} if which=="levels" else dict([a.split("=") for a in ()])
        kw=dict(n_folds=2) if which!="levels" else {}
        SurvivalCTMLE({f"a{i}":i for i in range(lev)},reference="a0",outcome_learner=LogisticRegression(),horizons=[6],selection_folds=2,random_state=0,**kw).fit(dd); S["fits"]=S.get("fits",0)+1
except Stop: pass
print(which,S,"%.3f"%(tm["exact"]/tm["shipped"]))
