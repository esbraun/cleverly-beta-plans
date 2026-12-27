"""Rule A = W with no event among its followers. Both hazard algorithms, hazard and iterated mean."""
from common import *
from cleverly.longitudinal import LTMLE
from cleverly.longitudinal import DynamicRegimen
from sklearn.linear_model import LogisticRegression
n=int(sys.argv[1]) if len(sys.argv)>1 else 4000
def run(tag,d,learner,mech,alone=False,**kw):
    try:
        r=LTMLE({**{"rule":DynamicRegimen("rule",(lambda h: np.asarray(h["W"]).astype(int),),rule_kind="known")},**({} if alone else {"ctl":0})},reference="rule" if alone else "ctl",horizons=[1],simultaneous=False,random_state=0,n_folds=2,outcome_learner=learner,treatment_learner=mech,**kw).fit(d,outcome=["Y1"],treatment="A",baseline=["W"])
    except Exception as e:
        print(tag,"RAISED",type(e).__name__,str(e)[:300]); return
    show(tag,r)
    for k,f in list(r.fits.items())[:4]:
        h=getattr(f,"hazard",None)
        if h is not None: print("     ",k,"conv",h.converged,"it",h.n_iter,h.failure,"floor",getattr(getattr(h,"outcome_floor",None),"lower",None),"score",np.round(h.score,16),"rel",h.trace[-1:]); 
        else: print("     ",k,[(x.converged,x.failure) for x in getattr(f,"fluctuations",[])] )
    print("     reason:",next(iter(r.estimates.values())).support.reason[-330:])
rng=np.random.default_rng(0)
w=np.repeat([0,0,1,1],n//4); a=np.tile([0,1],n//2)
exact=pd.DataFrame(dict(W=w,A=a,Y1=(a!=w).astype(int)))
truth=KnownClass(lambda x: X(x))
if len(sys.argv)>2: 
    print("columns probe")
def X(x):
    if x.shape[1]!=2: print("design",x.shape,x[:3])
    # columns of the design hold W and A; the exact hazard is one where they differ
    return (np.round(x[:,0])!=np.round(x[:,1])).astype(float)
print("== exact law, exact hazard")
for t in ("iterative","one_step"): run("exact "+t,exact,truth,half(),survival_model="hazard",targeting=t)
for al in ("iterative","one_step"): run("alone "+al,exact,truth,half(),alone=True,survival_model="hazard",targeting=al)
print("== natural: events only off the rule, 20% there, fitted learners")
y=np.where(a!=w,rng.random(n)<.2,0).astype(int)
nat=pd.DataFrame(dict(W=w,A=a,Y1=y))
from sklearn.tree import DecisionTreeClassifier
class Inter(LogisticRegression):
    def __init__(self): super().__init__(C=1e6)
    def _d(self,x): x=np.asarray(x); return np.column_stack([x,x[:,0]*x[:,1]])
    def fit(self,x,y,sample_weight=None): return super().fit(self._d(x),y,sample_weight)
    def predict_proba(self,x): return super().predict_proba(self._d(x))
for nm,l in (("tree",DecisionTreeClassifier(max_depth=3)),("logit",LogisticRegression()),("logit x",Inter())):
    for alone in (False,True):
        for al in ("iterative","one_step"): run(f"nat {nm} {al[:4]} {'alone' if alone else ''}",nat,l,LogisticRegression(),alone=alone,survival_model="hazard",targeting=al,**({"step_size":.01} if al=="one_step" else {}))
