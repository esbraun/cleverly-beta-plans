"""p68: learned_rule_truth vs independent refit + exact quad + MC, for 3 fit configurations."""
import numpy as np, warnings
from dataclasses import replace
from scipy.integrate import quad
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures
from cleverly import CausalStudy, LearnedRuleValue, PointTreatment, CrossFitting, ModelSpec, Runtime, TMLEMethod
from cleverly.datasets import make_treatment_rules, navigation_protocol, learned_rule_truth
warnings.filterwarnings("ignore")
def ex(x): return 1/(1+np.exp(-x))
def Q(a,w,s): return ex(0.8-0.6*w-0.3*s+a*(0.1+w))
out=[]; P=lambda *a:(print(*a),out.append(" ".join(map(str,a))))
om=make_pipeline(PolynomialFeatures(2,interaction_only=True,include_bias=False),LogisticRegression(C=1e6,max_iter=5000))
import sys; rng=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 555); N=2_000_000
wm=rng.uniform(-1,1,N); sm=(rng.random(N)<0.5).astype(float); um=rng.random(N)

def value_of(model):
    """exact value of rule 'P(1)>P(0)' by quad with breakpoints at the rule's switch points."""
    tot=0; offered=[]
    for s in (0.,1.):
        def r(w):
            w=np.atleast_1d(w); X0=np.column_stack([np.zeros_like(w),w,np.full_like(w,s)]); X1=X0.copy(); X1[:,0]=1
            return (model.predict_proba(X1)[:,1]-model.predict_proba(X0)[:,1]>0).astype(float)
        g=np.linspace(-1,1,20001); rg=r(g); sw=g[1:][np.diff(rg)!=0]
        brk=[]
        for x in sw:  # refine each switch by bisection
            lo,hi=x-1e-4,x
            for _ in range(60):
                mid=(lo+hi)/2; (lo,hi)=(mid,hi) if r(mid)[0]==r(lo)[0] else (lo,mid)
            brk.append((lo+hi)/2)
        f=lambda w: (lambda p: p*Q(1,w,s)+(1-p)*Q(0,w,s))(r(w)[0])
        edges=[-1,*brk,1]
        tot+=0.5*sum(quad(f,edges[i],edges[i+1],epsabs=1e-13,epsrel=1e-13)[0] for i in range(len(edges)-1))/2
        offered.append(brk)
    # MC
    X0=np.column_stack([np.zeros(N),wm,sm]); X1=X0.copy(); X1[:,0]=1
    p=(model.predict_proba(X1)[:,1]>model.predict_proba(X0)[:,1]).astype(float)
    y=(um<Q(p,wm,sm)).astype(float)
    return tot, y.mean(), y.std()/np.sqrt(N), offered

def check(label, n, seed, cf):
    fr,tr=make_treatment_rules(n=n,seed=seed)
    prot=navigation_protocol()
    study=CausalStudy(fr,design=PointTreatment(outcome="home_30",treatment="offer",adjustment=("need","lives_alone")),protocol=prot)
    m=TMLEMethod(models=ModelSpec(outcome_learner=om,treatment_learner=LogisticRegression(C=1e6,max_iter=1000)),
                 cross_fitting=cf,runtime=Runtime(random_state=13,n_jobs=1))
    res=study.identify(LearnedRuleValue()).estimate(method=m)
    truth=learned_rule_truth(res,om)
    X=fr[["offer","need","lives_alone"]].to_numpy(float); Y=fr["home_30"].to_numpy(float)
    fitted=res.nuisance.regimes.values[:,1,0]>0.5
    folds=res.nuisance.folds; fw=np.asarray(res.extra["learned_rule"].splits[0].fold_weights)
    vals=[];mcs=[];ses=[];mism=0;sizes=[]
    for (train,test) in folds:
        rows=np.arange(n) if folds.is_single else np.asarray(train); test=np.asarray(test)
        mod=clone(om).fit(X[rows],Y[rows])
        Xt0=X[test].copy();Xt0[:,0]=0;Xt1=X[test].copy();Xt1[:,0]=1
        mism+=int(np.sum((mod.predict_proba(Xt1)[:,1]>mod.predict_proba(Xt0)[:,1])!=fitted[test]))
        v,mc,se,brk=value_of(mod); vals.append(v);mcs.append(mc);ses.append(se);sizes.append(len(test))
    mine=float(np.dot(fw,vals)); mc=float(np.dot(fw,mcs)); se=float(np.dot(fw,ses))  # folds share the same MC draws (perfectly correlated)
    P(f"{label}: n_folds {len(vals)} weights {np.round(fw,4).tolist()} sizes {sizes[:3]}... mismatching rows {mism}")
    P(f"  learned_rule_truth {truth:.8f} | my quad {mine:.8f} gap {truth-mine:.2e} | MC {mc:.6f} z {(truth-mc)/se:.2f} | best {tr['ey_best_rule']:.6f} psi {res['ey_learned_rule[learned rule]'].psi:.4f}")
    return fw,sizes

fw,sz=check("tutorial 10-fold fold_eval", 2000, 7, CrossFitting(n_folds=10, fold_evaluation=True))
P("  fold weights == 1/V:", np.allclose(fw,0.1))
fw,sz=check("10-fold stacked (fold_evaluation=False)", 1995, 11, CrossFitting(n_folds=10, fold_evaluation=False))
P("  stacked weights == row shares:", np.allclose(fw,np.array(sz)/sum(sz)))
check("in-sample cross_fit disabled", 2000, 7, CrossFitting(enabled=False))
check("5-fold fold_eval n=600", 600, 21, CrossFitting(n_folds=5, fold_evaluation=True))
open("/home/user/cleverly-beta-plans/rows/X183/probes/out/p68_learned_rule.txt" if len(sys.argv)<2 else "/tmp/audit-X183/C/p68_alt.txt","w").write("\n".join(out)+"\n")
