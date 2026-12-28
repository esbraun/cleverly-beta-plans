"""The fold weights in the record of a fold-average policy, plan section 3 item 6. Run it in a checkout of the build of X334 (written against
cleverly-tmle e33d5e53). Three folds of 300, 400 and 500 rows, chance 1/2 of each level; the policy keeps the treatment in the first and the
third fold and sets it to 0 in the second, against "always 0". 20 events at level 1, all in the second fold. "code" is the record as built,
"rule" the chances of each row's own fold times W / (V W_k). Then a point fit of a dose, and one longitudinal node."""
import sys,warnings,dataclasses;warnings.filterwarnings("ignore");sys.path[:0]=["src","."]
import numpy as np,pandas as pd
from sklearn.dummy import DummyClassifier,DummyRegressor
from sklearn.linear_model import LogisticRegression
from cleverly.estimators import TMLE
from cleverly.interventions import FittedPolicy,ModifiedPolicy,Shift
from cleverly.interventions.policy import induced_probabilities
from cleverly.learners.crossfit import Folds
import importlib;M=importlib.import_module("cleverly.estimators.tmle")
from cleverly.inference._hidden import hidden_variance,_groups
cap=[];orig=M._point_records
def spy(ctx,nu,index,inter,st):
    r=orig(ctx,nu,index,inter,st);cap.append((ctx,nu,index,r));return r
M._point_records=spy
KEEP=ModifiedPolicy("keep",apply=lambda a,h:np.asarray(a),policy_kind="known");ZERO=ModifiedPolicy("zero",apply=lambda a,h:np.zeros(len(a)),policy_kind="known")
def alt(*p):
    c=iter(p);return FittedPolicy("alternate",fit=lambda f:next(c),target="fold_average")
sizes=[300,400,500];owner=np.repeat([0,1,2],sizes);n=1200
TMLE._folds=lambda self,prepared,seed=None:Folds(assignment=owner,n_folds=3)
def fixed(ctx,nu,index,r):
    P=nu.policies;rows=np.arange(ctx.n) if index is None else index;w=np.asarray(ctx.weights);out={}
    R=np.ones((ctx.n,P.weights.shape[1]),bool) if P.component_rows is None else P.component_rows[rows]
    s=w.sum()/np.array([w[R[:,c]].sum() for c in range(R.shape[1])]);
    for code,rec in r.items():
        j=int(code);co=P.weights[j]*s*R
        if P.component_codes is None:
            ch=(ctx.submodel.observed*co).sum(1)[:,None];out[code]=dataclasses.replace(rec,chances=(ch,));continue
        g=rec.population.nodes[0].bounded;ch=sum(co[:,[c]]*induced_probabilities(P.component_codes[rows,c],g) for c in range(R.shape[1]))
        q=rec.predictions[0].copy()
        out[code]=dataclasses.replace(rec,chances=(ch,),predictions=(q,))
    return out
def run(pol,frame,**k):
    cap.clear();S=dict(outcome_learner=DummyClassifier(),treatment_learner=DummyClassifier(),n_folds=3,random_state=1,simultaneous=False);S.update(k)
    cont=S.pop("cont",False);f=TMLE(policies=pol,reference=pol[-1].name,**S).fit(frame,treatment="A",outcome="Y",covariates=["W"],**({"treatment_kind":"continuous"} if cont else {}))
    ctx,nu,ix,r=cap[-1];new=fixed(ctx,nu,ix,r);m=ctx.means
    for nm,rec in(("code",r),("rule",new)):
        a,b=rec[0.0],rec[1.0];G=_groups(a,b,.05);t=sum(s*e for _,s,e,_ in G);
        P=nu.policies;co=lambda j:P.weights[j]*(ctx.weights.sum()/np.array([ctx.weights[(np.ones(ctx.n,bool) if P.component_rows is None else P.component_rows[:,c])].sum() for c in range(P.weights.shape[1])]))*(1 if P.component_rows is None else P.component_rows)
        res=a.residuals[0];true=ctx.weights*(ctx.submodel.observed*(co(0)-co(1))).sum(1)*res
        print(nm,"added %.6e"%hidden_variance(a,b,.05),"| residual part of curve off by",float(abs(t-true).max()),"| groups",[(s,"%.3e"%b_) for _,s,_,b_ in G])
    rs=f if hasattr(f,'estimates') else next(iter(f.values())) if hasattr(f,'values') else f[0];e=[v for v in rs.estimates.values() if v.bounds==(-1,1)][0];print(e.name,e.psi,"var",e.variance,"se^2",(e.std_error**2 if e.name and not str(e.inference).count("boundary") and e.inference in("influence_curve",) else e.inference),e.interval_scale,e.support.label,"r",e.implied_correlation if hasattr(e,"implied_correlation") else "")
A=np.tile([0,1],600);W=np.tile([0,0,1,1],300);Y=np.zeros(n,int)
Y[(A==0)&(np.arange(n)%20==0)]=1          # 60 events at level 0, evenly spread
Y[np.flatnonzero((A==1)&(owner==1))[:20]]=1 # 20 events at level 1, only in the fold whose policy is zero
fr=pd.DataFrame(dict(A=A,W=W,Y=Y));print("events lvl0 by fold",[Y[(A==0)&(owner==k)].sum() for k in range(3)])
run([alt(KEEP,ZERO,KEEP),ZERO],fr)
from cleverly.inference.node_variance import hazard_bound
print("hand",(hazard_bound(150,.05)*200/1200/1.959963984540054)**2)
fr2=fr.copy();fr2["Y"]=0;fr2.loc[(A==0)&(np.arange(n)%20==0),"Y"]=1;print("-- no event at level 1");run([alt(KEEP,ZERO,KEEP),ZERO],fr2)
print("-- continuous, same shift in every fold / unlike")
rng=np.random.default_rng(5);d=rng.normal(size=n);y=(rng.random(n)<np.where(d>1,.02,.1)).astype(int);fc=pd.DataFrame(dict(A=d,W=rng.normal(size=n),Y=y))
S=lambda s:Shift(s,cap=None)
for p in ([alt(S(.5),S(.5),S(.5)),S(0.)],[alt(S(.5),S(.2),S(.8)),S(0.)]):
    try: run(p,fc,cont=True,outcome_learner=LogisticRegression(),treatment_learner=LogisticRegression(),density_bins=10)
    except Exception as x: import traceback;traceback.print_exc()

print("-- longitudinal, one node, the same data and folds")
from cleverly.longitudinal import LTMLE,DynamicRegimen
from cleverly.longitudinal import estimator as LE
LE._SequentialEstimator._folds=lambda self,data,seed=None:Folds(assignment=owner,n_folds=3)
f=LTMLE([DynamicRegimen("alt",(alt(KEEP,ZERO,KEEP),)),DynamicRegimen("zero",(ZERO,))],reference="zero",outcome_learner=DummyClassifier(),pseudo_learner=DummyRegressor(),n_folds=3,random_state=1,simultaneous=False).fit(fr,treatment=["A"],baseline=["W"],outcome="Y",treatment_probabilities={"A":{0:np.full(n,.5),1:np.full(n,.5)}})
fi={k:v for k,v in f.fits.items()};print(list(fi)[:4])
e=[v for v in f.estimates.values() if v.bounds==(-1,1)][0];recs=[v._record for v in f.estimates.values() if v.bounds==(0,1)]
print(e.name,e.psi,"var",e.variance,"se^2",(e.std_error**2 if e.name and not str(e.inference).count("boundary") and e.inference in("influence_curve",) else e.inference),e.interval_scale,e.support.label)
a,b=recs[:2]
if not a.chances[0][:,1].any(): a,b=b,a
r=n/3/np.asarray(sizes)[owner][:,None];a2=dataclasses.replace(a,chances=(a.chances[0]*r,)+tuple(a.chances[1:]))
print("record as built %.6e, first node times r %.6e"%(hidden_variance(a,b,.05),hidden_variance(a2,b,.05)))

# each policy has its own targeted regression, so both sides read the first one's residual here
b1=dataclasses.replace(b,residuals=a.residuals);x,z=(f.fits[k].steps[0] for k in f.fits);res=x.pseudo_outcome-x.targeted;true=(r[:,0]*x.clever-z.clever)*res
print("signed parts less the residual part of the curve: %.1e with r, %.1e without"%tuple(abs(sum(q*e for _,q,e,_ in _groups(p,b1,.05))-true).max() for p in(a2,a)))
