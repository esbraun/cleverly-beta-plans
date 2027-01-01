"""Exact X424 clustered.py screen keys. Use BASE and X413 separately."""
from frequency import *

def one(law,i):
    l=pole.LAWS[law]
    rng=np.random.default_rng([424,5503,list(pole.LAWS).index(law),i])
    p,g,q,pi=(np.asarray(l[k]) for k in ("pw","g","q","pi"))
    w=rng.choice(2,2000,p=p)
    a=rng.binomial(1,g[w])
    r=rng.binomial(1,pi[a,w])
    y=np.where(r,rng.binomial(1,q[a,w]),np.nan)
    d=pd.DataFrame(dict(W=w,A=a,R=r,Y=y,Z=np.arange(len(a))//4))
    f=c.TMLE(outcome_learner=c.ix(),treatment_learner=c.lr(),missingness_learner=c.ix(),
             cross_fit=False,simultaneous=False,random_state=1,
             estimands=("par","paf","ate","ey1")).fit(
             d,delta="R",outcome="Y",treatment="A",covariates=["W"]).single()
    for key,t in (("ate",(q[1]-q[0])@p),("ey1",q[1]@p)):
        e=f[key]
        lo,hi=e.plugin_interval
        codes_now={x.code for x in getattr(e,"cautions",())}
        replay=read(f,f["ey1"],(1,)) if hasattr(e,"cautions") else "-"
        print(law,i,key,e.support.label,int(lo<=t<=hi),"+".join(sorted(codes_now)) or "-",replay)

warnings.simplefilter("ignore")
with patch.object(mod,"_point_records",record):
    for name in sys.argv[2:]:
        for i in range(int(sys.argv[1])): one(name,i)
