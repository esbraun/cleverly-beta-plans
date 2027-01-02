"""Sized rule (in units, >.10 withholds) when a nuisance model is wrong. SDR, one baseline W, visits 1 and 2.
args: law models lo hi. models: right, gwrong (treatment model ignores W), qwrong (outcome models ignore W)."""
from adv import *
from sklearn.dummy import DummyClassifier,DummyRegressor
from cleverly._inference_status import status_record
# n, share of W=1, P(A|W=1), P(A|W=0), visit-2 risk of treated (W=1, W=0), of untreated, visit-1 risk
LAWS2={"rare_hot":(600,.1,.1,.5,.5,0.,.2,.2),"rare_mid":(600,.2,.1,.5,.1,0.,.2,.2),"conf":(600,.5,.2,.8,.03,.003,.2,.2),
"conf_big":(2000,.3,.05,.6,.06,.0005,.1,.1),"mild":(600,.5,.35,.65,.015,.005,.2,.2)}
def dr(law,i):
    n,s,p1,p0,r1,r0,b,h=LAWS2[law]; r=np.random.default_rng([0x401,0xE0+list(LAWS2).index(law),i])
    w=(r.random(n)<s)*1; a=(r.random(n)<np.where(w==1,p1,p0))*1; y=r.random(n)<h
    z=y|(r.random(n)<np.where(a==1,np.where(w==1,r1,r0),b))
    return pd.DataFrame(dict(W=w,A=a,Y1=y*1.,Y2=z*1.)),(1-h)*(s*r1+(1-s)*r0-b)
def ft(d,mod):
    q,g=mod=="qwrong",mod=="gwrong"
    return SDR({"a":1,"b":0},msm=MSM(design=design,terms=("intercept","a"),design_kind="known"),simultaneous=False,n_folds=1,random_state=1,
      outcome_learner=DummyClassifier() if q else LogisticRegression(C=1e6),pseudo_learner=DummyRegressor() if q else LinearRegression(),
      treatment_learner=DummyClassifier() if g else LogisticRegression(C=1e6),horizons=[2]).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"])
if __name__=="__main__":
    warnings.simplefilter("ignore"); law,mod,lo,hi=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); c=Counter(); ref=0; n="msm_regimen[a]"; t=time.time()
    for i in range(lo,hi):
        d,tr=dr(law,i); ev=d.Y2[(d.A==1)&(d.Y1==0)].any()
        if ev:
            if ref>=100: continue
            ref+=1
        e=(r:=ft(d,mod)).estimates[n]
        if not e.supplies_inference: c["hit" if not ev else "no hit",e.inference]+=1; continue
        cov=bool(e.ci[0]<=tr<=e.ci[1])
        if ev: c["no hit",cov]+=1
        else: c["hit","shows" if ushare(r,n)<=.1 else "withholds",e.inference if e.inference!="influence_curve" else "no caution",cov]+=1
    print(law,mod,{" ".join(map(str,k)):v for k,v in sorted(c.items(),key=str)},round(time.time()-t),"s",flush=True)
