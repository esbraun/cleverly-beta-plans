"""Bound B of plan rev 3 against main's risk rows. usage: bound.py law R"""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
from multiprocessing import Pool
def one(x):
    law,seed=x; rng=np.random.default_rng([11,seed]); n=2000; w=rng.normal(size=n)
    if law.startswith("null"):       # S=0: never treated... no untreated row; S=1 effect 0; true effect at S=0 is d
        d=float(law[4:]); s=(rng.permutation(n)<1000)*1.; tau=np.where(s==1,0.,d); hole=s==0; vals=np.unique(s)
        a=np.where(hole,1,rng.binomial(1,.5,n)); y=.5*w+.2*s+a*tau+rng.normal(size=n)
    else:                            # three values, the middle one equal to the average effect
        d=float(law[3:]); g=rng.permutation(n)%3; s=np.array([-.4,0.,.4])[g]; tau=np.array([-.4,d,.4])[g]; hole=g==1
        a=np.where(hole,1,rng.binomial(1,.5,n)); y=.5*w+a*tau+rng.normal(size=n)
    f=pd.DataFrame(dict(Y=y,A=a,S=s,W=w))
    r=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","S"))).identify(ConditionalContrast(Modifiers(["S"]))).assess_score("S",computed_from=["S"],score_kind="external",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=5,random_state=0,q_bounds=(-14.,14.))
    e=r.estimates["risk_difference"]; b=r.estimates; ate=b["calibration[(intercept)]"].psi+b["calibration[S]"].psi*s.mean()
    P=hole.mean(); w0=2*abs(s[hole][0]-ate); R=y.std(); se=np.sqrt(e.variance)
    truth=np.mean(s**2-2*s*tau)+np.mean(tau)**2
    B=R*P*w0; return e.psi-truth,se,B/se,(B+(R*P)**2)/se,abs(e.psi-truth)<=1.96*se
if __name__=="__main__":
    for law in sys.argv[2:]:
        with Pool(3) as p: d=pd.DataFrame(p.map(one,[(law,i) for i in range(int(sys.argv[1]))],4),columns="err se B B2 cov".split())
        s=d[d.B<=.25]
        print(law,"shown by the rule %d of %d"%(len(s),len(d)),"| shown: bias %.3f SE %.3f coverage %.3f"%(s.err.mean(),s.se.mean(),s["cov"].mean()),"| with the square: shown",int((d.B2<=.25).sum()),flush=True)
