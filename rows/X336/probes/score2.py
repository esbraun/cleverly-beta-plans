"""Score cells: d. usage: score2.py R"""
import sys; sys.path.insert(0,"/tmp/x336")
from law import *
from multiprocessing import Pool
def one(x):
    case,seed=x; rng=np.random.default_rng([5,seed]); n=2000; w=rng.uniform(-1,1,n)
    if case=="three":   # 3-valued score, no untreated row at s=2
        g=rng.permutation(n)%3; s=g.astype(float)*.5; eff=np.array([.2,.4,1.2])[g]; hole=g==2; truth_eff=[.2,.4,1.2]
        s2=None
    else:               # two binary scores, no untreated row in the joint cell (1,0)
        g=rng.permutation(n)%4; s=(g>=2).astype(float); s2=(g%2).astype(float); eff=np.array([.2,.4,1.2,.5])[g]; hole=g==2
    base=np.where(hole,.8,0.)                    # the untreated mean of the hole differs from the others
    p=np.where(hole,1.,.5); a=(rng.uniform(size=n)<p).astype(int)
    y=.5*w+base+a*eff+rng.normal(size=n)
    f=pd.DataFrame(dict(A=a,W=w,S=s,Y=y)); 
    adj=("W","S")
    if s2 is not None: f["S2"]=s2; adj=("W","S","S2")
    st=CausalStudy(f,design=PointTreatment(outcome="Y",treatment="A",adjustment=adj)).identify(ConditionalContrast(Modifiers(list(adj[1:]))))
    k=dict(compare="S2",compare_computed_from=["S2"]) if s2 is not None else {}
    e=st.assess_score("S",computed_from=["S"],score_kind="external",outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(),random_state=0,cross_fit=False,q_bounds=(-12.,14.),**k).estimates
    vals=np.array([.2,.4,1.2]) if case=="three" else np.array([.2,.4,1.2,.5]); ate=vals.mean()
    S=np.array([0,.5,1.]) if case=="three" else np.array([0,0,1.,1.]); S2=np.array([0,1.,0,1.])
    r=lambda q:np.mean(q**2-2*q*vals)
    X=np.column_stack([np.ones(len(S)),S]); beta=np.linalg.lstsq(X,vals,rcond=None)[0]
    t={"risk_difference":r(S)+ate**2,"calibration[S]":beta[1]}
    if s2 is not None: t["risk_difference[S - S2]"]=r(S)-r(S2)
    return [(case,q,e[q].psi-v,np.sqrt(e[q].variance),e[q].supplies_inference,e[q].supplies_inference and e[q].ci[0]<=v<=e[q].ci[1],e[q].inference) for q,v in t.items()]
if __name__=="__main__":
    with Pool(2) as p: rows=sum(p.imap_unordered(one,[(c,i) for c in ("three","joint") for i in range(int(sys.argv[1]))],4),[])
    d=pd.DataFrame(rows,columns="case q err se shown cov st".split()); print(d.groupby(["case","q"]).agg(n=("err","size"),bias=("err","mean"),se=("se","mean"),shown=("shown","mean"),cov=("cov","mean"),st=("st","first")).round(3).to_string())
