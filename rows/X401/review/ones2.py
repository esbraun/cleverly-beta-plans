"""Last visit at which every follower of a HAS the event. Two laws. SDR, difference coefficient."""
from lib import *
from collections import Counter
from check import fit, design
from cleverly.longitudinal import DynamicRegimen
import time
def ordinary(i,n=600,p1=.2,pa=.99,pb=.5):
    r=np.random.default_rng([0x401,78,i]); w,a=r.integers(2,size=(2,n))
    y=r.random(n)<p1; z=y|(r.random(n)<np.where(a,pa,pb))
    return pd.DataFrame(dict(W=w,A=a,B=np.where(y,np.nan,r.integers(2,size=n)),wt=1.,Y1=y*1.,Y2=z*1.)),(1-p1)*(pa-pb),(a==1)&~y
def thin(i,n=2400,pa=.945,pb=.5,share=.06):
    r=np.random.default_rng([0x401,79,i]); w=r.integers(2,size=n); a=r.integers(2,size=n)
    y=r.random(n)<.2; b=np.where(y,np.nan,(r.random(n)<share)*1.)
    z=y|(r.random(n)<np.where(np.nan_to_num(b)==1,pa,pb))
    return pd.DataFrame(dict(W=w,A=a,B=b,Y1=y*1.,Y2=z*1.,wt=1.)),.8*(pa-pb),b==1
def go(d,kind,cls=SDR,msm=True):
    if kind=="ordinary": return fit(d,cls,msm=msm)
    plans=[DynamicRegimen("a",(1,1)),DynamicRegimen("b",(0,0))]
    return cls(plans,msm=MSM(design=design,terms=("intercept","a"),design_kind="known") if msm else None,reference=None if msm else "b",simultaneous=False,n_folds=1,random_state=1,outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),horizons=[2]).fit(d,outcome=["Y1","Y2"],treatment=["A","B"],baseline=["W"])
if __name__=="__main__":
    warnings.simplefilter("ignore"); t=time.time()
    kind,lo,hi=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); c=Counter(); k=0
    for i in range(lo,hi):
        d,truth,m=(ordinary if kind=="ordinary" else thin)(i)
        if kind!="ordinary": m=m&(d.A==1)
        if not d.Y2[m].all(): continue
        k+=1; r=go(d,kind); e=r.estimates["msm_regimen[a]"]; h=hits(r)[e.name]; h2=hits(r,True)[e.name]
        sh=e.inference=="influence_curve"
        if k==1: print(i,int(m.sum()),e.psi,truth,e.inference,e.ci if sh else "",e.support.label,"rev1",h,"endpoint",h2,"direct",{n:x.inference for n,x in go(d,kind,msm=False).estimates.items()})
        c["rev1 hit" if h else "rev1 keeps",e.inference,bool(e.ci[0]<=truth<=e.ci[1]) if sh else None]+=1
    print(kind,"exposed",k,"of",hi-lo,dict(c),round(time.time()-t))
