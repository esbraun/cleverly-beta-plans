"""python bb.py base|build|mine FIRST LAST: same draws, three libraries.
mine = base with the reviewer's own rule; it finds each row's probability by its score value, so it knows no slices."""
import sys
which=sys.argv[1];sys.path.insert(0,"../cleverly-tmle/src" if which=="build" else "../base/src")
from h import *
import h,pickle,cleverly
from laws import LAWS
from cleverly import ReplicateDesign
def myrule(B,X,e,w,plug,resid):
    S=h.S
    if which!="mine" or S["off"]:return B
    if S["key"] is None:g=S["ginv"]
    else:g=S["ginv"][[S["key"][round(float(v),9)] for v in X[:,-1]]]
    w=w/w.sum();k=w>0;tot=plug+resid*g
    A=np.einsum("i,ij,ik->jk",(w*tot*e*(1-e))[k],X[k],X[k]);f=np.sqrt((w*w).sum())
    m=np.linalg.eigvals(np.linalg.solve(B,A)).real.min();t=1.
    if f>=1 and m<f:t=0.
    while t and 1-t+t*m<f:t/=2
    return t*A+(1-t)*B
if which!="build":
    for fn in(ec.score_assessment,tb.effect_modification_coefficients):fn.__globals__["rule"]=myrule
def run(d,proj,pair=None,strata=None,learner=None,opts={},off=False,**roles):
    S=h.S;S["off"]=off;arms=sorted(d.A.unique());t,r=pair or (1,0)
    p=np.array([d[f"p{int(a)}"].iloc[i] for i,a in enumerate(d.A)]);S["ginv"]=np.where(d.A.isin([t,r]),1/p,0.)
    S["key"]={round(float(v),9):i for i,v in enumerate(d.S)} if proj else None
    if "w" in d:roles={"weights":"w","mechanism_law":"target"}|roles
    if "C" in d:roles["cluster"]="C"
    if strata:roles["strata"]=(strata,)
    st=CausalStudy(d,design=PointTreatment(outcome="Y",treatment="A",adjustment=tuple(c for c in d if c[0] in "SVG"),treatment_probabilities={int(a):f"p{int(a)}" for a in arms},**roles))
    o=dict(outcome_learner=learner or LogisticRegression(),cross_fit=False,random_state=1)|opts
    kw={} if pair is None else dict(treatment=pair[0],reference=pair[1])
    if proj:es=st.identify(ConditionalContrast(Modifiers(["S"]),scale="log_ratio",model=Linear(["S"]),**kw)).estimate(**o).estimates.items()
    else:es=[(n+str(a),b) for a,n,b in st.identify(ConditionalContrast(Modifiers(["S"]),**kw)).assess_score("S",computed_from=["S"],score_kind="external",scale="log_ratio",**o).rows()]
    return {k:(b.psi,b.std_error if b.supplies_inference else np.nan,*(b.ci if b.supplies_inference else (np.nan,)*2),b.inference,b.support.label) for k,b in es}
def cases(j):
    R=lambda k:np.random.default_rng([881,j,k])
    d,_=LAWS["ordinary"](R(1),240);cv=dict(cross_fit=True,n_folds=5)
    yield "stacked",True,d,dict(opts=cv);yield "foldtarget",True,d,dict(opts=cv|dict(targeting_scheme="fold"));yield "repeats",True,d,dict(opts=cv|dict(repeats=3))
    yield "swap",True,d,dict(pair=(0,1));yield "swap",False,d,dict(pair=(0,1))
    yield "repeats5",True,d,dict(opts=cv|dict(repeats=2))
    yield "collinear",True,d.assign(V=1e-6*d.V+d.S),{}
    g=d.assign(G=np.arange(240)%2);yield "strata",True,g,dict(strata="G")
    yield "strata+weights",True,g.assign(w=R(2).exponential(size=240)*(R(3).random(240)>.2)),dict(strata="G")
    a=R(4).choice(3,240,p=[.3,.45,.25]);m=d.assign(A=a,p0=.3,p1=.45,p2=.25,Y=R(5).binomial(1,expit(-.5+.3*d.S+.2*a)))
    yield "third",True,m,dict(pair=(2,0));yield "third",False,m,dict(pair=(2,1))
    yield "fold+weights+clusters",True,d.assign(w=R(6).exponential(size=240),C=np.arange(240)//4),dict(opts=cv|dict(targeting_scheme="fold"))
    yield "cluster jackknife",True,d.assign(C=np.arange(240)//8),dict(opts=dict(cluster_variance="jackknife"))
    yield "JK1",True,d.assign(w=1.,**{f"r{i}":np.where(np.arange(240)//12==i,0.,20/19) for i in range(20)}),dict(replicates=ReplicateDesign(tuple(f"r{i}" for i in range(20)),"JK1"))
    for o in(3e4,1e5,2e5,4e5):yield f"offset{o:.0e}",True,d.assign(S=d.S+o),{};yield f"offset{o:.0e}",False,d.assign(S=d.S+o),{}
    yield "bootstrap",True,d,dict(opts=dict(n_bootstrap=5))
    yield "OUT sample law",True,d.assign(w=R(7).exponential(size=240)),dict(mechanism_law="sample",off=True,opts=dict(treatment_learner=LogisticRegression()))
if __name__=="__main__":
    warnings.simplefilter("ignore");z={}
    for j in range(int(sys.argv[2]),int(sys.argv[3])):
        for n,P,d,kw in cases(j):
            try:z[n,P,j]=run(d,P,**kw)
            except Exception as x:z[n,P,j]=type(x).__name__+": "+str(x)[:110]
        pickle.dump(z,open(f"b2_{which}_{sys.argv[2]}.pkl","wb"));print(which,j,cleverly.__file__,flush=True)
