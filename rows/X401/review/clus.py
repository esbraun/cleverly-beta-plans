"""Clusters that share one fate at visit 2: G clusters of m, event at visit 2 with prob p for a whole treated cluster."""
from rival import *
def dr(i,G=60,m=10,p=.05,h1=.2,hb=.2):
    r=np.random.default_rng([0x401,900,i]); g=np.repeat(np.arange(G),m); n=G*m
    a=r.permutation(np.arange(G)%2)[g]; w=r.integers(2,size=n); y=r.random(n)<h1
    fate=r.random(G)<p; z=y|np.where(a==1,fate[g],r.random(n)<hb)
    return pd.DataFrame(dict(W=w,A=a,g=g,Y1=y*1.,Y2=z*1.))
def ft(d): return SDR({"a":1,"b":0},msm=MSM(design=design,terms=("intercept","a"),design_kind="known"),simultaneous=False,n_folds=1,random_state=1,outcome_learner=LogisticRegression(),pseudo_learner=LinearRegression(),treatment_learner=LogisticRegression(),horizons=[2]).fit(d,outcome=["Y1","Y2"],treatment="A",baseline=["W"],id="g")
if __name__=="__main__":
    warnings.simplefilter("ignore"); p=float(sys.argv[1]); N=int(sys.argv[2])
    run((lambda i:dr(i,p=p),ft),{"msm_regimen[a]":.8*(p-.2),"msm_regimen[intercept]":1-.64},range(N),f"60 clusters of 10, whole-cluster fate p={p}")
