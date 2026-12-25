"""rare: a 7-value score whose top value has 3 rows of 2000, randomised arms. compare: binary score with an empty arm at S=1, compared with a continuous score."""
import os; os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
from cleverly.learners import GLM
from multiprocessing import Pool
def one(x):
    kind,seed=x; rng=np.random.default_rng([7,seed]); n=2000; w=rng.normal(size=n)
    if kind=="rare":
        k=np.repeat(np.arange(7),(700,600,400,200,77,20,3)); s=rng.permutation(k)/6.; p=np.full(n,.5); a=rng.binomial(1,p); tau=.1+.8*s; f0=0*s; z=None
        pat,arms=np.unique(np.column_stack([s,a]),axis=0),2; empty=len(pat)<14
    else:
        s=(rng.permutation(n)<1000).astype(float); p=np.where(s==1,.98,.5); a=np.where(s==1,1,rng.binomial(1,.5,n)); tau=.3+.6*s; f0=.8*s; empty=True
    y=.5*w+f0*(1 if kind!="rare" else 0)+a*tau+rng.normal(size=n)
    f=pd.DataFrame(dict(Y=y,A=a,S=s,W=w)); 
    if kind=="compare": f["Z"]=.3+.2*w
    adj=("W","S") + (("Z",) if kind=="compare" else ())
    ident=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","S"))).identify(ConditionalContrast(Modifiers(["S"])))
    kw=dict(computed_from=["S"],score_kind="external",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),n_folds=5,random_state=0,q_bounds=(-14.,14.),outcome_by_arm=(kind=="rare"))
    if kind=="compare":
        ident=CausalStudy(f.drop(columns="Z").assign(Z=f.Z),design=PointTreatment(outcome="Y",treatment="A",adjustment=("W","S"))).identify(ConditionalContrast(Modifiers(["S"])))
        kw.update(compare="Z",compare_computed_from=["W"])
    r=ident.assess_score("S",**kw); e=r.estimates["risk_difference"]
    truth=np.mean(s**2-2*s*tau)+np.mean(tau)**2
    c=r.estimates["calibration[S]"]
    return kind,empty,e.psi-truth,np.sqrt(e.variance),e.supplies_inference and e.ci[0]<=truth<=e.ci[1],e.supplies_inference,c.inference
if __name__=="__main__":
    with Pool(3) as p: rows=p.map(one,[(sys.argv[1],s) for s in range(int(sys.argv[2]))],4)
    d=pd.DataFrame(rows,columns="kind empty err se cov shown cal".split()); print(d.cal.value_counts().to_dict())
    print(d.groupby("empty").agg(n=("err","size"),bias=("err","mean"),sd=("err","std"),se=("se","mean"),shown=("shown","mean"),cov=("cov","mean")).round(4))
